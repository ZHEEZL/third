using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.Shapes;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Layout;
using Avalonia.Media;
using Avalonia.Platform.Storage;
using Avalonia.Styling;
using third.Models;
using Path = System.IO.Path;

namespace third;

public partial class MainWindow : Window
{
    private static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

    // Часть 1
    private readonly CustomStack<string> _stack = new();
    private string _stackFile = "";
    private string _stackBenchTsv = "";
    private string _rpnFile = "";
    private bool _infixHasError;

    // Часть 2
    private readonly CustomQueue<string> _customQueue = new();
    private readonly Queue<string> _stdQueue = new();
    private string _queueFile = "";
    private string _queueBenchTsv = "";

    // Часть 3
    private readonly DoublyLinkedPlaylist _playlist = new();
    private readonly BrowserHistoryEngine _browser = new();
    private readonly PrintSpoolerEngine _spooler = new();
    private readonly TrieAutocompleteEngine _trie = new();
    private readonly List<string> _spoolerEvents = new();

    // Часть 4
    private CustomLinkedList _list = CustomLinkedList.FromString("10 20 30 20 40 50");
    private string _listsFile = "";

    public MainWindow()
    {
        InitializeComponent();
        Opened += (_, _) => FitToScreen();
        Pages.SizeChanged += (_, e) => AdaptListLayout(e.NewSize.Width);

        string dir = AppContext.BaseDirectory;
        _stackFile = _queueFile = Path.Combine(dir, "input.txt");
        _rpnFile = Path.Combine(dir, "rpn_input.txt");
        _listsFile = Path.Combine(dir, "lists_input.txt");
        EnsureFile(_stackFile, "3 4 1,56 1,7 1,cat 2 5 4");
        EnsureFile(_rpnFile, "7 8 + 3 2 + /");
        EnsureFile(_listsFile, "50 60 70 80");

        // Часть 1
        LoadFileInto(_stackFile, StackFileBox, StackFilePath);
        RenderStack();
        RunStackFile();
        LoadRpnFile();
        ConvertInfix();

        // Часть 2
        LoadFileInto(_queueFile, QueueFileBox, QueueFilePath);
        RenderQueues();
        RunQueueFile();

        // Часть 3
        RenderPlaylist();
        RenderBrowser();
        SpoolerEvent("Очередь печати создана, в ней 4 задания.");
        RenderTrie();

        // Часть 4
        LoadFileInto(_listsFile, ListsFileBox, ListsFilePath);
        RenderList();
        BuildTree();
    }

    // =====================================================================
    // Общие вспомогательные методы
    // =====================================================================

    /// <summary>На узком окне блок результатов списка уходит под функции.</summary>
    private void AdaptListLayout(double width)
    {
        bool narrow = width < 1000;
        if (narrow == (ListGrid.ColumnDefinitions.Count == 1)) return;
        ListGrid.ColumnDefinitions = new ColumnDefinitions(narrow ? "*" : "7*,20,5*");
        Grid.SetColumn(ListResultCard, narrow ? 0 : 2);
        Grid.SetRow(ListResultCard, narrow ? 1 : 0);
        ListResultCard.Margin = new Thickness(0, narrow ? 20 : 0, 0, 0);
    }

    /// <summary>Уменьшает окно до рабочей области экрана (без панели задач) и центрирует его.</summary>
    private void FitToScreen()
    {
        var screen = Screens.ScreenFromWindow(this) ?? Screens.Primary;
        if (screen == null) return;

        var area = screen.WorkingArea;          // в физических пикселях
        double scale = screen.Scaling;
        double maxW = area.Width / scale - 24;
        double maxH = area.Height / scale - 24;

        if (maxW < MinWidth || maxH < MinHeight)
        {
            WindowState = WindowState.Maximized;
            return;
        }

        Width = Math.Min(Width, maxW);
        Height = Math.Min(Height, maxH);
        Position = new PixelPoint(
            area.X + (int)((area.Width - Width * scale) / 2),
            area.Y + (int)((area.Height - Height * scale) / 2));
    }
    private static void EnsureFile(string path, string content)
    {
        if (!File.Exists(path)) File.WriteAllText(path, content);
    }

    private static void LoadFileInto(string path, TextBox box, TextBlock pathLabel)
    {
        try { box.Text = File.ReadAllText(path).TrimEnd(); }
        catch (Exception ex) { box.Text = ""; pathLabel.Text = $"Не удалось прочитать файл: {ex.Message}"; return; }
        pathLabel.Text = path;
    }

    private async Task<string?> PickTextFile(string title)
    {
        var top = TopLevel.GetTopLevel(this);
        if (top == null) return null;
        var files = await top.StorageProvider.OpenFilePickerAsync(new FilePickerOpenOptions
        {
            Title = title,
            AllowMultiple = false,
            FileTypeFilter = new[]
            {
                new FilePickerFileType("Текстовые файлы") { Patterns = new[] { "*.txt" } },
                FilePickerFileTypes.All
            }
        });
        return files.Count > 0 ? files[0].TryGetLocalPath() : null;
    }

    private async Task CopyToClipboard(string text)
    {
        var clip = TopLevel.GetTopLevel(this)?.Clipboard;
        if (clip != null) await clip.SetTextAsync(text);
    }

    private static void ShowResult(Border box, TextBlock tb, string text, bool error = false)
    {
        box.Background = Ui.Br(error ? Ui.DangerSoft : Ui.AccentSoft);
        tb.Foreground = Ui.Br(error ? Ui.Danger : Ui.AccentDark);
        tb.Text = text;
    }

    private static string Fmt(double v) => v.ToString("0.###", Inv);

    // =====================================================================
    // Навигация
    // =====================================================================
    private void OnNavClick(object? sender, RoutedEventArgs e)
    {
        if (sender is not Button btn || btn.Tag is not string page) return;
        foreach (var child in Pages.Children)
            child.IsVisible = child.Name == page;
        foreach (var nav in new[] { NavStack, NavRpn, NavQueue, NavApps, NavList, NavTree })
            nav.Classes.Set("active", nav == btn);
    }

    private void OnToggleTheme(object? sender, RoutedEventArgs e)
    {
        if (Application.Current == null) return;
        bool nextDark = !Ui.IsDark;
        Application.Current.RequestedThemeVariant = nextDark ? ThemeVariant.Dark : ThemeVariant.Light;
        if (sender is Button btn)
            btn.Content = nextDark ? "☀  Светлая тема" : "☾  Тёмная тема";
        RefreshThemeVisuals();
    }

    private void RefreshThemeVisuals()
    {
        RenderStack();
        RunStackFile();
        EvaluatePostfix();
        ConvertInfix();
        RenderQueues();
        RunQueueFile();
        RenderPlaylist();
        RenderBrowser();
        RenderSpooler();
        RenderTrie();
        RenderList();
        BuildTree();

        StackResultBox.Background = Ui.Br(Ui.AccentSoft);
        StackResultText.Foreground = Ui.Br(Ui.AccentDark);
        QueueResultBox.Background = Ui.Br(Ui.AccentSoft);
        QueueResultText.Foreground = Ui.Br(Ui.AccentDark);
    }

    // =====================================================================
    // ЧАСТЬ 1. СТЕК
    // =====================================================================
    private void RenderStack()
    {
        StackVisual.Children.Clear();
        var items = _stack.ToTopDownList();
        StackCountText.Text = $"элементов: {items.Count}";

        if (items.Count == 0)
        {
            StackVisual.Children.Add(new Border
            {
                Width = 160, Height = 60, CornerRadius = new CornerRadius(8),
                BorderBrush = Ui.Br(Ui.SlateBorder), BorderThickness = new Thickness(1.5),
                Child = new TextBlock { Text = "стек пуст", Foreground = Ui.Br(Ui.MutedLight), HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center }
            });
        }

        int shown = Math.Min(items.Count, 40);
        for (int i = 0; i < shown; i++)
        {
            var row = new Grid { ColumnDefinitions = new ColumnDefinitions("1.4*,3*,1.4*"), Margin = new Thickness(0, 0, 0, 5) };
            var node = Ui.Node(items[i], highlight: i == 0, minWidth: 0);
            Grid.SetColumn(node, 1);
            row.Children.Add(node);
            if (i == 0)
            {
                var lbl = Ui.T("вершина", 12, Ui.Accent, FontWeight.SemiBold);
                lbl.HorizontalAlignment = HorizontalAlignment.Right;
                lbl.Margin = new Thickness(0, 0, 8, 0);
                row.Children.Add(lbl);
            }
            StackVisual.Children.Add(row);
        }
        if (items.Count > shown)
            StackVisual.Children.Add(Ui.T($"… и ещё {items.Count - shown}", 12, Ui.Muted));

        var floor = new Grid { ColumnDefinitions = new ColumnDefinitions("1.4*,3*,1.4*") };
        var bar = new Border { Height = 5, CornerRadius = new CornerRadius(3), Background = Ui.Br(Ui.MutedLight), Margin = new Thickness(-10, 2, -10, 0) };
        Grid.SetColumn(bar, 1);
        floor.Children.Add(bar);
        StackVisual.Children.Add(floor);
        StackVisual.Children.Add(new TextBlock { Text = "дно", FontSize = 11, Foreground = Ui.Br(Ui.MutedLight), HorizontalAlignment = HorizontalAlignment.Center });
    }

    private void StackDone(string text, bool error = false)
    {
        ShowResult(StackResultBox, StackResultText, text, error);
        RenderStack();
    }

    private void OnStackPush(object? sender, RoutedEventArgs e)
    {
        string v = (StackValueBox.Text ?? "").Trim();
        if (v.Length == 0) { StackDone("Введите элемент для Push.", true); return; }
        if (v.Contains(' ')) { StackDone("Элемент не должен содержать пробелов (в файле пробел разделяет команды).", true); return; }
        _stack.Push(v);
        StackDone($"Push({v}) — элемент «{v}» на вершине стека.");
    }

    private void OnStackPop(object? sender, RoutedEventArgs e)
    {
        if (_stack.IsEmpty()) { StackDone("Pop(): стек пуст.", true); return; }
        StackDone($"Pop() → «{_stack.Pop()}»");
    }

    private void OnStackTop(object? sender, RoutedEventArgs e)
    {
        if (_stack.IsEmpty()) { StackDone("Top(): стек пуст.", true); return; }
        StackDone($"Top() → «{_stack.Top()}»");
    }

    private void OnStackIsEmpty(object? sender, RoutedEventArgs e) =>
        StackDone($"isEmpty() → {(_stack.IsEmpty() ? "true" : "false")}");

    private void OnStackPrint(object? sender, RoutedEventArgs e) =>
        StackDone($"Print() → {_stack.Print()}");

    private void OnStackClear(object? sender, RoutedEventArgs e)
    {
        _stack.Clear();
        StackDone("Стек очищен.");
    }

    private async void OnStackOpenFile(object? sender, RoutedEventArgs e)
    {
        var path = await PickTextFile("Файл команд для стека");
        if (path == null) return;
        _stackFile = path;
        LoadFileInto(path, StackFileBox, StackFilePath);
        RunStackFile();
    }

    private void OnStackSaveFile(object? sender, RoutedEventArgs e)
    {
        File.WriteAllText(_stackFile, StackFileBox.Text ?? "");
        StackFilePath.Text = $"{_stackFile} — сохранено";
    }

    private void OnStackRunFile(object? sender, RoutedEventArgs e)
    {
        File.WriteAllText(_stackFile, StackFileBox.Text ?? "");
        RunStackFile();
    }

    private void RunStackFile()
    {
        try
        {
            var sw = Stopwatch.StartNew();
            string text = File.ReadAllText(_stackFile);
            var tokens = StackCommandProcessor.Tokenize(text);
            sw.Stop();

            // Прогон на временном стеке, чтобы в замер не попала JIT-компиляция
            StackCommandProcessor.Execute(tokens, new CustomStack<string>(), new List<OpRow>());
            _stack.Clear();
            var rows = new List<OpRow>();
            double exec = StackCommandProcessor.Execute(tokens, _stack, rows);

            StackRunStats.Children.Clear();
            StackRunStats.Children.Add(Ui.Stat("Команд", Ui.N(tokens.Length)));
            StackRunStats.Children.Add(Ui.Stat("Считывание файла", $"{Ui.Ms(sw.Elapsed.TotalMilliseconds)} мс"));
            StackRunStats.Children.Add(Ui.Stat("Выполнение операций", $"{Ui.Ms(exec)} мс"));
            StackRunStats.Children.Add(Ui.Stat("Всего", $"{Ui.Ms(sw.Elapsed.TotalMilliseconds + exec)} мс", Ui.Accent));

            var shown = rows.Take(500).ToList();
            var cells = shown.Select(r => new Control[]
            {
                Ui.Cell(r.Index.ToString(), Ui.Muted),
                Ui.Cell(r.Command, mono: true, bold: true),
                Ui.Cell(r.Operation, mono: true),
                Ui.Cell(r.Result, r.IsError ? Ui.Danger : Ui.Text, mono: !r.IsError)
            }).ToList();
            var table = new StackPanel { Spacing = 6 };
            table.Children.Add(Ui.Table(new[] { "№", "Команда", "Операция", "Результат" }, "50,110,150,*", cells));
            if (rows.Count > shown.Count)
                table.Children.Add(Ui.T($"Показаны первые {shown.Count} из {Ui.N(rows.Count)} операций.", 12, Ui.Muted));
            StackRunTable.Child = table;

            RenderStack();
            // Итог выполнения файла показан в блоке выполнения, плашку ручного управления возвращаем в исходный вид
            StackResultBox.ClearValue(Border.BackgroundProperty);
            StackResultText.ClearValue(TextBlock.ForegroundProperty);
            StackResultText.Text = "Результат операции появится здесь";
        }
        catch (Exception ex)
        {
            StackRunTable.Child = Ui.T($"Ошибка: {ex.Message}", 13, Ui.Danger, wrap: true);
        }
    }

    private async void OnStackBench(object? sender, RoutedEventArgs e)
    {
        StackBenchBtn.IsEnabled = false;
        StackBenchStatus.Text = "Выполняются замеры… (несколько секунд)";
        try
        {
            string tmp = Path.Combine(AppContext.BaseDirectory, "stack_benchmark_input.txt");
            var results = await Task.Run(() => StackCommandProcessor.RunBenchmarks(tmp));

            var cells = results.Select(r => new Control[]
            {
                Ui.Cell(r.Name, bold: true),
                Ui.Cell(Ui.N(r.Ops), right: true),
                Ui.Cell(r.Composition, Ui.Muted),
                Ui.Cell(Ui.Ms(r.ReadMs), mono: true, right: true),
                Ui.Cell(Ui.Ms(r.ExecMs), mono: true, right: true),
                Ui.Cell(Ui.Ms(r.TotalMs), mono: true, bold: true, right: true),
                Ui.Cell((r.ExecMs * 1e6 / r.Ops).ToString("0", Inv), mono: true, right: true),
            }).ToList();
            StackBenchTable.Child = Ui.Table(
                new[] { "Набор", "Операций", "Состав", "Считывание, мс", "Выполнение, мс", "Всего, мс", "нс / операцию" },
                "1.3*,95,2*,115,120,100,110", cells,
                rightAlign: new[] { false, true, false, true, true, true, true });

            var sb = new StringBuilder();
            sb.AppendLine("Набор\tОпераций\tСостав\tСчитывание, мс\tВыполнение, мс\tВсего, мс");
            foreach (var r in results)
                sb.AppendLine($"{r.Name}\t{r.Ops}\t{r.Composition}\t{Ui.Ms(r.ReadMs)}\t{Ui.Ms(r.ExecMs)}\t{Ui.Ms(r.TotalMs)}");
            _stackBenchTsv = sb.ToString();
            StackBenchCopyBtn.IsEnabled = true;

            var small = results.First(r => r.Ops == 1_000);
            var huge = results.First(r => r.Ops == 1_000_000);
            var push = results.First(r => r.Name == "Только Push");
            var read = results.First(r => r.Name == "Только чтение");
            var print = results.First(r => r.Name == "Push + Print");
            var balanced = results.Where(r => r.Composition.StartsWith("50%")).ToList();
            double nsMin = balanced.Min(r => r.ExecMs * 1e6 / r.Ops), nsMax = balanced.Max(r => r.ExecMs * 1e6 / r.Ops);
            StackBenchNotes.Text =
                $"Число операций выросло в 1000 раз (1 000 → 1 000 000), время выполнения — в {huge.ExecMs / Math.Max(small.ExecMs, 1e-6):0} раз. " +
                $"Время на одну операцию при этом остаётся в пределах {nsMin:0}–{nsMax:0} нс: Push, Pop, Top и isEmpty работают только с головой списка за O(1), и общее время растёт примерно пропорционально числу операций. " +
                $"На наборах одной длины (100 000) время зависит от состава: Top/isEmpty — {Ui.Ms(read.ExecMs)} мс, только Push — {Ui.Ms(push.ExecMs)} мс " +
                $"(на каждый элемент создаётся узел), Push с периодическим Print — {Ui.Ms(print.ExecMs)} мс, потому что Print обходит весь стек за O(N).";
            StackBenchNotes.IsVisible = true;
            StackBenchStatus.Text = $"Готово: {results.Count} наборов, {DateTime.Now:HH:mm:ss}.";
        }
        catch (Exception ex)
        {
            StackBenchStatus.Text = $"Ошибка замеров: {ex.Message}";
        }
        finally
        {
            StackBenchBtn.IsEnabled = true;
        }
    }

    private async void OnStackBenchCopy(object? sender, RoutedEventArgs e)
    {
        await CopyToClipboard(_stackBenchTsv);
        StackBenchStatus.Text = "Таблица скопирована — её можно вставить в Word или Excel.";
    }

    // =====================================================================
    // ЧАСТЬ 1. ПОСТФИКСНАЯ ЗАПИСЬ
    // =====================================================================
    private void LoadRpnFile()
    {
        try
        {
            PostfixBox.Text = File.ReadAllText(_rpnFile).Trim();
            RpnFilePath.Text = _rpnFile;
        }
        catch (Exception ex)
        {
            RpnFilePath.Text = $"Не удалось прочитать файл: {ex.Message}";
        }
        EvaluatePostfix();
    }

    private async void OnRpnOpenFile(object? sender, RoutedEventArgs e)
    {
        var path = await PickTextFile("Файл с постфиксной записью");
        if (path == null) return;
        _rpnFile = path;
        LoadRpnFile();
    }

    private void OnRpnLoadFile(object? sender, RoutedEventArgs e) => LoadRpnFile();

    private void OnRpnSaveFile(object? sender, RoutedEventArgs e)
    {
        File.WriteAllText(_rpnFile, PostfixBox.Text ?? "");
        RpnFilePath.Text = $"{_rpnFile} — сохранено";
    }

    private void OnEvaluatePostfix(object? sender, RoutedEventArgs e) => EvaluatePostfix();

    private void EvaluatePostfix()
    {
        RpnCups.Children.Clear();
        try
        {
            var res = RpnCalculator.EvaluatePostfix(PostfixBox.Text ?? "");
            RpnResultBox.Background = Ui.Br(Ui.AccentSoft);
            RpnResultText.Foreground = Ui.Br(Ui.AccentDark);
            RpnResultText.Text = RpnCalculator.Fmt(res.Result);

            int maxDepth = Math.Max(1, res.MaxStackDepth);
            foreach (var step in res.Steps)
                RpnCups.Children.Add(BuildCup(step, maxDepth));

            var cells = res.Steps.Select(s => new Control[]
            {
                Ui.Cell(s.StepNumber.ToString(), Ui.Muted),
                Ui.Cell(s.Token, Ui.Accent, mono: true, bold: true),
                Ui.Cell(s.ActionDescription, mono: true),
                Ui.Cell(string.Join("  ", Enumerable.Reverse(s.StackSnapshotBottomUp)), mono: true)
            }).ToList();
            RpnStepsTable.Child = Ui.Table(new[] { "Шаг", "Токен", "Действие со стеком", "Стек (вершина → дно)" }, "50,70,2*,*", cells);

            RpnComplexityText.Text =
                $"Для текущего выражения N = {res.TokenCount} токенов: {res.NumberCount} чисел, {res.BinaryCount} бинарных операций, {res.UnaryCount} функций.\n" +
                "Алгоритм просматривает запись слева направо ровно один раз. Число → 1 Push; бинарная операция → 2 Pop + 1 Push; функция → 1 Pop + 1 Push. " +
                "Каждая операция стека работает с головой связного списка и стоит O(1).\n" +
                $"Операций со стеком: {res.PushCount} Push + {res.PopCount} Pop = {res.PushCount + res.PopCount} ≤ 3N = {3 * res.TokenCount}.\n" +
                "Время: T(N) = c₁·(числа) + c₂·(операции) ≤ 3c·N  ⇒  T(N) = O(N) — линейная сложность.\n" +
                $"Память: стек хранит не больше N значений, здесь максимум {res.MaxStackDepth}. В худшем случае (сначала все числа, потом все операции) M(N) = O(N).";
        }
        catch (Exception ex)
        {
            RpnResultBox.Background = Ui.Br(Ui.DangerSoft);
            RpnResultText.Foreground = Ui.Br(Ui.Danger);
            RpnResultText.Text = ex.Message;
            RpnStepsTable.Child = null;
        }
    }

    private static Control BuildCup(RpnStep step, int maxDepth)
    {
        var stack = new StackPanel { Spacing = 4, VerticalAlignment = VerticalAlignment.Bottom };
        for (int i = step.StackSnapshotBottomUp.Count - 1; i >= 0; i--)
        {
            bool top = i == step.StackSnapshotBottomUp.Count - 1;
            var node = Ui.Node(step.StackSnapshotBottomUp[i], highlight: top, minWidth: 60, fontSize: 13);
            node.Padding = new Thickness(6, 4);
            stack.Children.Add(node);
        }
        stack.Children.Add(new Border { Height = 4, CornerRadius = new CornerRadius(2), Background = Ui.Br(Ui.Muted) });

        var token = Ui.T(step.Token, 15, Ui.Accent, FontWeight.Bold, mono: true);
        token.HorizontalAlignment = HorizontalAlignment.Center;
        var arrow = Ui.T("↓", 14, Ui.MutedLight);
        arrow.HorizontalAlignment = HorizontalAlignment.Center;

        var grid = new Grid
        {
            RowDefinitions = new RowDefinitions("Auto,Auto,*"),
            Width = 76,
            Height = 60 + maxDepth * 33 + 8
        };
        Grid.SetRow(arrow, 1);
        Grid.SetRow(stack, 2);
        grid.Children.Add(token);
        grid.Children.Add(arrow);
        grid.Children.Add(stack);
        return grid;
    }

    private void OnInfixPreset(object? sender, RoutedEventArgs e)
    {
        if (sender is Button { Tag: string expr })
        {
            InfixBox.Text = expr;
            ConvertInfix();
        }
    }

    private void OnConvertInfix(object? sender, RoutedEventArgs e) => ConvertInfix();

    private void ConvertInfix()
    {
        try
        {
            var trace = new List<ShuntStep>();
            string postfix = RpnCalculator.InfixToPostfix(InfixBox.Text ?? "", trace);
            _infixHasError = false;
            InfixResultText.Foreground = Ui.Br(Ui.AccentDark);
            InfixResultText.Text = postfix;

            var cells = trace.Select(s => new Control[]
            {
                Ui.Cell(s.Index.ToString(), Ui.Muted),
                Ui.Cell(s.Token, Ui.Accent, mono: true, bold: true),
                Ui.Cell(s.Action),
                Ui.Cell(s.OpStack, mono: true),
                Ui.Cell(s.Output, mono: true)
            }).ToList();
            ShuntTable.Child = Ui.Table(new[] { "№", "Токен", "Действие", "Стек операций (вершина → дно)", "Выход" }, "45,70,1.6*,*,1.4*", cells);
        }
        catch (Exception ex)
        {
            _infixHasError = true;
            InfixResultText.Foreground = Ui.Br(Ui.Danger);
            InfixResultText.Text = ex.Message;
            ShuntTable.Child = null;
        }
    }

    private void OnUseConvertedPostfix(object? sender, RoutedEventArgs e)
    {
        if (_infixHasError) return;
        PostfixBox.Text = InfixResultText.Text;
        EvaluatePostfix();
    }

    private async void OnRpnMeasure(object? sender, RoutedEventArgs e)
    {
        RpnMeasureBtn.IsEnabled = false;
        RpnComplexityTable.Child = Ui.T("Выполняются замеры…", 13, Ui.Muted);
        try
        {
            var points = await Task.Run(RpnCalculator.MeasureComplexity);
            var cells = points.Select(p => new Control[]
            {
                Ui.Cell(Ui.N(p.N), right: true, mono: true),
                Ui.Cell(Ui.Ms(p.EvalMs), right: true, mono: true),
                Ui.Cell(p.NsPerToken.ToString("0.0", Inv), right: true, mono: true, bold: true),
                Ui.Cell(Ui.Ms(p.ConvertMs), right: true, mono: true),
            }).ToList();
            var panel = new StackPanel { Spacing = 8 };
            panel.Children.Add(Ui.Table(new[] { "Токенов N", "Вычисление, мс", "нс на токен", "Перевод инфикс → постфикс, мс" },
                "*,*,*,*", cells, rightAlign: new[] { true, true, true, true }));
            double grow = points[^1].EvalMs / Math.Max(points[0].EvalMs, 1e-6);
            panel.Children.Add(Ui.T($"N вырос в {points[^1].N / points[0].N} раз, время вычисления — в {grow:0} раз. Время на один токен не растёт с ростом N (при максимальном N около {points[^1].NsPerToken:0} нс), значит T(N) растёт не быстрее линейного. Небольшое снижение на малых N — прогрев JIT и накладные расходы.",
                13, Ui.Muted, wrap: true));
            RpnComplexityTable.Child = panel;
        }
        catch (Exception ex)
        {
            RpnComplexityTable.Child = Ui.T($"Ошибка: {ex.Message}", 13, Ui.Danger);
        }
        finally
        {
            RpnMeasureBtn.IsEnabled = true;
        }
    }

    // =====================================================================
    // ЧАСТЬ 2. ОЧЕРЕДЬ
    // =====================================================================
    private void RenderQueues()
    {
        var custom = _customQueue.ToList();
        QueueCustomLabel.Text = $"Своя очередь (связный список) — элементов: {custom.Count}";
        QueueVisualCustom.Children.Clear();
        if (custom.Count == 0)
            QueueVisualCustom.Children.Add(Ui.Placeholder("очередь пуста  (head = tail = NULL)"));
        else
        {
            QueueVisualCustom.Children.Add(Ui.T("head", 12, Ui.Accent, FontWeight.SemiBold, mono: true));
            QueueVisualCustom.Children.Add(Ui.Arrow());
            int shown = Math.Min(custom.Count, 30);
            for (int i = 0; i < shown; i++)
            {
                QueueVisualCustom.Children.Add(Ui.Node(custom[i], highlight: i == 0));
                QueueVisualCustom.Children.Add(Ui.Arrow());
            }
            if (custom.Count > shown)
            {
                QueueVisualCustom.Children.Add(Ui.T($"… ещё {custom.Count - shown}", 12, Ui.Muted));
                QueueVisualCustom.Children.Add(Ui.Arrow());
            }
            QueueVisualCustom.Children.Add(Ui.NullTag());
            QueueVisualCustom.Children.Add(Ui.T("   ← tail", 12, Ui.Accent, FontWeight.SemiBold, mono: true));
        }

        var std = _stdQueue.ToList();
        QueueStdLabel.Text = $"Queue<T> (кольцевой массив) — элементов: {std.Count}";
        QueueVisualStd.Children.Clear();
        if (std.Count == 0)
            QueueVisualStd.Children.Add(Ui.Placeholder("очередь пуста"));
        else
        {
            int shown = Math.Min(std.Count, 30);
            for (int i = 0; i < shown; i++)
            {
                var cell = Ui.Node(std[i], bg: i == 0 ? Ui.TealSoft : Ui.NodeBg, border: Ui.TealBorder);
                cell.CornerRadius = new CornerRadius(i == 0 ? 8 : 0, i == shown - 1 ? 8 : 0, i == shown - 1 ? 8 : 0, i == 0 ? 8 : 0);
                cell.Margin = new Thickness(i == 0 ? 0 : -1.5, 0, 0, 0);
                QueueVisualStd.Children.Add(cell);
            }
            if (std.Count > shown)
                QueueVisualStd.Children.Add(Ui.T($"  … ещё {std.Count - shown}", 12, Ui.Muted));
        }
    }

    private void QueueDone(string text, bool error = false)
    {
        ShowResult(QueueResultBox, QueueResultText, text, error);
        RenderQueues();
    }

    private void OnQueueEnqueue(object? sender, RoutedEventArgs e)
    {
        string v = (QueueValueBox.Text ?? "").Trim();
        if (v.Length == 0) { QueueDone("Введите элемент для Enqueue.", true); return; }
        if (v.Contains(' ')) { QueueDone("Элемент не должен содержать пробелов (в файле пробел разделяет команды).", true); return; }
        _customQueue.Enqueue(v);
        _stdQueue.Enqueue(v);
        QueueDone($"Enqueue({v}) — элемент «{v}» в конце обеих очередей.");
    }

    private void OnQueueDequeue(object? sender, RoutedEventArgs e)
    {
        if (_customQueue.IsEmpty()) { QueueDone("Dequeue(): очередь пуста.", true); return; }
        string a = _customQueue.Dequeue();
        string b = _stdQueue.Dequeue();
        QueueDone($"Dequeue() → своя «{a}», Queue<T> «{b}»");
    }

    private void OnQueuePeek(object? sender, RoutedEventArgs e)
    {
        if (_customQueue.IsEmpty()) { QueueDone("Peek(): очередь пуста.", true); return; }
        QueueDone($"Peek() → своя «{_customQueue.Peek()}», Queue<T> «{_stdQueue.Peek()}»");
    }

    private void OnQueueIsEmpty(object? sender, RoutedEventArgs e) =>
        QueueDone($"isEmpty() → своя {(_customQueue.IsEmpty() ? "true" : "false")}, Queue<T> {(_stdQueue.Count == 0 ? "true" : "false")}");

    private void OnQueuePrint(object? sender, RoutedEventArgs e) =>
        QueueDone($"Print() → {_customQueue.Print()}");

    private void OnQueueClear(object? sender, RoutedEventArgs e)
    {
        _customQueue.Clear();
        _stdQueue.Clear();
        QueueDone("Обе очереди очищены.");
    }

    private async void OnQueueOpenFile(object? sender, RoutedEventArgs e)
    {
        var path = await PickTextFile("Файл команд для очереди");
        if (path == null) return;
        _queueFile = path;
        LoadFileInto(path, QueueFileBox, QueueFilePath);
        RunQueueFile();
    }

    private void OnQueueSaveFile(object? sender, RoutedEventArgs e)
    {
        File.WriteAllText(_queueFile, QueueFileBox.Text ?? "");
        QueueFilePath.Text = $"{_queueFile} — сохранено";
    }

    private void OnQueueRunFile(object? sender, RoutedEventArgs e)
    {
        File.WriteAllText(_queueFile, QueueFileBox.Text ?? "");
        RunQueueFile();
    }

    private void RunQueueFile()
    {
        try
        {
            var sw = Stopwatch.StartNew();
            var tokens = StackCommandProcessor.Tokenize(File.ReadAllText(_queueFile));
            sw.Stop();

            // Прогон на временных очередях, чтобы в замер не попала JIT-компиляция
            QueueCommandProcessor.ExecuteBoth(tokens, new CustomQueue<string>(), new Queue<string>());
            _customQueue.Clear();
            _stdQueue.Clear();
            var (rows, cMs, sMs) = QueueCommandProcessor.ExecuteBoth(tokens, _customQueue, _stdQueue);

            QueueRunStats.Children.Clear();
            QueueRunStats.Children.Add(Ui.Stat("Команд", Ui.N(tokens.Length)));
            QueueRunStats.Children.Add(Ui.Stat("Считывание файла", $"{Ui.Ms(sw.Elapsed.TotalMilliseconds)} мс"));
            QueueRunStats.Children.Add(Ui.Stat("Своя очередь", $"{Ui.Ms(cMs)} мс", Ui.Accent));
            QueueRunStats.Children.Add(Ui.Stat("Queue<T>", $"{Ui.Ms(sMs)} мс", Ui.TealText));

            var shown = rows.Take(500).ToList();
            var cells = shown.Select(r => new Control[]
            {
                Ui.Cell(r.Index.ToString(), Ui.Muted),
                Ui.Cell(r.Command, mono: true, bold: true),
                Ui.Cell(r.Operation),
                Ui.Cell(r.CustomResult, r.IsError ? Ui.Danger : Ui.Text, mono: true),
                Ui.Cell(r.StdResult, r.IsError ? Ui.Danger : Ui.Text, mono: true)
            }).ToList();
            var panel = new StackPanel { Spacing = 6 };
            panel.Children.Add(Ui.Table(new[] { "№", "Команда", "Операция", "Своя очередь", "Queue<T>" }, "50,100,130,*,*", cells));
            if (rows.Count > shown.Count)
                panel.Children.Add(Ui.T($"Показаны первые {shown.Count} из {Ui.N(rows.Count)} операций.", 12, Ui.Muted));
            QueueRunTable.Child = panel;

            RenderQueues();
            // Итог выполнения файла показан в блоке выполнения, плашку ручного управления возвращаем в исходный вид
            QueueResultBox.ClearValue(Border.BackgroundProperty);
            QueueResultText.ClearValue(TextBlock.ForegroundProperty);
            QueueResultText.Text = "Результат операции появится здесь";
        }
        catch (Exception ex)
        {
            QueueRunTable.Child = Ui.T($"Ошибка: {ex.Message}", 13, Ui.Danger, wrap: true);
        }
    }

    private async void OnQueueBench(object? sender, RoutedEventArgs e)
    {
        QueueBenchBtn.IsEnabled = false;
        QueueBenchStatus.Text = "Выполняются замеры… (около 10–20 секунд)";
        try
        {
            string tmp = Path.Combine(AppContext.BaseDirectory, "queue_benchmark_input.txt");
            var results = await Task.Run(() => QueueCommandProcessor.RunBenchmarks(tmp));

            QueueBenchTables.Children.Clear();
            QueueBenchTables.Children.Add(Ui.Legend((Ui.Accent, "своя очередь (связный список)"), (Ui.Teal, "Queue<T>")));

            var tsv = new StringBuilder();
            QueueBenchmarkResult? maxRow = null;
            foreach (var group in results.GroupBy(r => r.Group))
            {
                var list = group.ToList();
                double max = list.Max(r => Math.Max(r.CustomMs, r.StdMs));
                QueueBenchmarkResult? highlight = null;
                if (group.Key == QueueCommandProcessor.GroupComposition)
                    highlight = maxRow = list.OrderByDescending(r => r.DiffMs).First();

                var cells = list.Select(r => new Control[]
                {
                    new StackPanel
                    {
                        Spacing = 2,
                        Children =
                        {
                            Ui.Cell(r.Name, bold: true),
                            r == highlight ? Ui.T("максимальное расхождение", 11, Ui.Warn, FontWeight.SemiBold) : new Control()
                        }
                    },
                    Ui.Cell(Ui.N(r.Ops), right: true),
                    Ui.Cell(Ui.Ms(r.ReadMs), mono: true, right: true),
                    Ui.Cell(Ui.Ms(r.CustomMs), Ui.Accent, mono: true, bold: true, right: true),
                    Ui.Cell(Ui.Ms(r.StdMs), Ui.TealText, mono: true, bold: true, right: true),
                    Ui.Cell(Ui.Ms(r.DiffMs), mono: true, right: true),
                    Ui.Cell($"{r.Ratio:0.0}× · {r.Faster} быстрее", Ui.Muted),
                    Ui.Bars(r.CustomMs, r.StdMs, max)
                }).ToList();

                QueueBenchTables.Children.Add(new StackPanel
                {
                    Spacing = 8,
                    Children =
                    {
                        Ui.T(group.Key, 14, Ui.Text, FontWeight.SemiBold),
                        Ui.Table(new[] { "Набор операций", "Операций", "Считывание, мс", "Своя, мс", "Queue<T>, мс", "Разница, мс", "Отношение", "" },
                            "1.8*,90,110,90,105,100,1.2*,180", cells,
                            list.Select(r => r == highlight ? Ui.WarnSoft : null).ToList(),
                            new[] { false, true, true, true, true, true, false, false })
                    }
                });

                tsv.AppendLine(group.Key);
                tsv.AppendLine("Набор\tОпераций\tСчитывание, мс\tСвоя очередь, мс\tQueue<T>, мс\tРазница, мс");
                foreach (var r in list)
                    tsv.AppendLine($"{r.Name}\t{r.Ops}\t{Ui.Ms(r.ReadMs)}\t{Ui.Ms(r.CustomMs)}\t{Ui.Ms(r.StdMs)}\t{Ui.Ms(r.DiffMs)}");
                tsv.AppendLine();
            }
            _queueBenchTsv = tsv.ToString();
            QueueBenchCopyBtn.IsEnabled = true;

            var len = results.Where(r => r.Group == QueueCommandProcessor.GroupLength).ToList();
            var comp = results.Where(r => r.Group == QueueCommandProcessor.GroupComposition).ToList();
            var minRow = comp.OrderBy(r => r.DiffMs).First();
            QueueBenchNotes.Text =
                $"1) Набор вырос в 1000 раз (1 000 → 1 000 000 операций), время своей очереди выросло в {len[^1].CustomMs / Math.Max(len[0].CustomMs, 1e-6):0} раз, " +
                $"Queue<T> — в {len[^1].StdMs / Math.Max(len[0].StdMs, 1e-6):0} раз; время на операцию: своя {len.Min(r => r.CustomMs * 1e6 / r.Ops):0}–{len.Max(r => r.CustomMs * 1e6 / r.Ops):0} нс, Queue<T> {len.Min(r => r.StdMs * 1e6 / r.Ops):0}–{len.Max(r => r.StdMs * 1e6 / r.Ops):0} нс. " +
                "Вставка в хвост и удаление из головы в обеих реализациях стоят O(1), поэтому общее время растёт примерно пропорционально длине набора. " +
                $"2) При одинаковой длине меньше всего реализации расходятся на наборе «{minRow.Name}» ({Ui.Ms(minRow.DiffMs)} мс), " +
                (maxRow != null ? $"больше всего по абсолютной разнице — на наборе «{maxRow.Name}» ({Ui.Ms(maxRow.DiffMs)} мс, быстрее {maxRow.Faster}). " : "") +
                $"Наибольшее отношение времён — на наборе «{comp.OrderByDescending(r => r.Ratio).First().Name}» ({comp.Max(r => r.Ratio):0.0}×). " +
                "Своя очередь при каждой вставке создаёт в куче новый узел, а Queue<T> записывает элемент в уже выделенный массив и расширяет его удвоением.";
            QueueBenchNotes.IsVisible = true;
            QueueBenchStatus.Text = $"Готово, {DateTime.Now:HH:mm:ss}.";
        }
        catch (Exception ex)
        {
            QueueBenchStatus.Text = $"Ошибка замеров: {ex.Message}";
        }
        finally
        {
            QueueBenchBtn.IsEnabled = true;
        }
    }

    private async void OnQueueBenchCopy(object? sender, RoutedEventArgs e)
    {
        await CopyToClipboard(_queueBenchTsv);
        QueueBenchStatus.Text = "Таблицы скопированы — их можно вставить в Word или Excel.";
    }

    // =====================================================================
    // ЧАСТЬ 3. ПРИМЕНЕНИЕ СТРУКТУР
    // =====================================================================
    private void RenderPlaylist()
    {
        var cur = _playlist.Current;
        if (cur == null)
        {
            PlaylistNow.Text = "Плейлист пуст";
            PlaylistLinks.Text = "Head = Tail = NULL";
        }
        else
        {
            PlaylistNow.Text = $"{cur.Artist} — {cur.TrackTitle}";
            PlaylistLinks.Text = $"Prev: {cur.Prev?.TrackTitle ?? "NULL"}   ·   Next: {cur.Next?.TrackTitle ?? "NULL"}   ·   {cur.Duration}";
        }

        PlaylistVisual.Children.Clear();
        PlaylistVisual.Children.Add(Ui.NullTag());
        for (var node = _playlist.Head; node != null; node = node.Next)
        {
            bool isCur = ReferenceEquals(node, _playlist.Current);
            PlaylistVisual.Children.Add(Ui.Arrow("⇄"));
            PlaylistVisual.Children.Add(new Border
            {
                Padding = new Thickness(12, 7),
                Margin = new Thickness(0, 4),
                CornerRadius = new CornerRadius(8),
                BorderThickness = new Thickness(1.5),
                BorderBrush = Ui.Br(isCur ? Ui.Accent : Ui.NodeBorder),
                Background = Ui.Br(isCur ? Ui.Accent : Ui.NodeBg),
                Child = new StackPanel
                {
                    Children =
                    {
                        Ui.T(node.TrackTitle, 13, isCur ? "#FFFFFF" : Ui.Text, FontWeight.SemiBold),
                        Ui.T($"{node.Artist} · {node.Duration}", 11, isCur ? "#C7D2FE" : Ui.Muted)
                    }
                }
            });
        }
        PlaylistVisual.Children.Add(Ui.Arrow("⇄"));
        PlaylistVisual.Children.Add(Ui.NullTag());
    }

    private void OnPlaylistPrev(object? sender, RoutedEventArgs e) { _playlist.MovePrev(); RenderPlaylist(); }
    private void OnPlaylistNext(object? sender, RoutedEventArgs e) { _playlist.MoveNext(); RenderPlaylist(); }
    private void OnPlaylistRemove(object? sender, RoutedEventArgs e) { _playlist.RemoveCurrent(); RenderPlaylist(); }

    private void OnPlaylistAdd(object? sender, RoutedEventArgs e)
    {
        string artist = (NewTrackArtistBox.Text ?? "").Trim();
        string title = (NewTrackTitleBox.Text ?? "").Trim();
        string dur = (NewTrackDurationBox.Text ?? "").Trim();
        if (title.Length == 0) return;
        _playlist.AddTrack(title, artist.Length == 0 ? "Неизвестный исполнитель" : artist, dur.Length == 0 ? "—" : dur);
        RenderPlaylist();
    }

    private void RenderBrowser()
    {
        BrowserUrlText.Text = _browser.CurrentUrl;
        BrowserBackBtn.IsEnabled = !_browser.BackStack.IsEmpty();
        BrowserForwardBtn.IsEnabled = !_browser.ForwardStack.IsEmpty();

        FillStack(BrowserBackVisual, BrowserBackLabel, "Стек «Назад»", _browser.BackStack.ToTopDownList());
        FillStack(BrowserFwdVisual, BrowserFwdLabel, "Стек «Вперёд»", _browser.ForwardStack.ToTopDownList());

        static void FillStack(StackPanel panel, TextBlock label, string name, List<string> items)
        {
            label.Text = $"{name} — {items.Count}";
            panel.Children.Clear();
            if (items.Count == 0) { panel.Children.Add(Ui.Placeholder("пусто")); return; }
            for (int i = 0; i < items.Count; i++)
            {
                var row = new Grid { ColumnDefinitions = new ColumnDefinitions("*,Auto") };
                var node = Ui.Node(items[i], highlight: i == 0, fontSize: 12);
                node.HorizontalAlignment = HorizontalAlignment.Stretch;
                row.Children.Add(node);
                if (i == 0)
                {
                    var t = Ui.T("← вершина", 11, Ui.Accent, FontWeight.SemiBold);
                    t.Margin = new Thickness(8, 0, 0, 0);
                    Grid.SetColumn(t, 1);
                    row.Children.Add(t);
                }
                panel.Children.Add(row);
            }
        }
    }

    private void OnBrowserBack(object? sender, RoutedEventArgs e) { _browser.GoBack(); RenderBrowser(); }
    private void OnBrowserForward(object? sender, RoutedEventArgs e) { _browser.GoForward(); RenderBrowser(); }

    private void OnBrowserVisit(object? sender, RoutedEventArgs e)
    {
        string url = (BrowserNewUrlBox.Text ?? "").Trim();
        if (url.Length == 0) return;
        _browser.Visit(url);
        BrowserNewUrlBox.Text = "";
        RenderBrowser();
    }

    private void OnBrowserUrlKeyDown(object? sender, KeyEventArgs e)
    {
        if (e.Key == Key.Enter) OnBrowserVisit(sender, e);
    }

    private void RenderSpooler()
    {
        SpoolerVisual.Children.Clear();
        var jobs = _spooler.GetQueueSnapshot();
        SpoolerVisual.Children.Add(Ui.T("head", 12, Ui.Accent, FontWeight.SemiBold, mono: true));
        SpoolerVisual.Children.Add(Ui.Arrow());
        if (jobs.Count == 0)
        {
            SpoolerVisual.Children.Add(Ui.NullTag());
            SpoolerVisual.Children.Add(Ui.T("   принтер свободен", 12, Ui.Muted));
        }
        foreach (var job in jobs)
        {
            var (bg, border, tag) = job.Priority switch
            {
                1 => (Ui.DangerSoft, Ui.DangerBorder, "срочно"),
                2 => (Ui.AccentSoft, Ui.NodeBorder, "обычный"),
                _ => (Ui.WellBg, Ui.SlateBorder, "низкий")
            };
            var cancel = new Button { Content = "✕", Classes = { "ghost", "small" }, Tag = job.JobId, Padding = new Thickness(7, 1), MinHeight = 22, FontSize = 11 };
            cancel.Click += OnSpoolerCancel;
            ToolTip.SetTip(cancel, "Отменить задание");
            SpoolerVisual.Children.Add(new Border
            {
                Background = Ui.Br(bg),
                BorderBrush = Ui.Br(border),
                BorderThickness = new Thickness(1.5),
                CornerRadius = new CornerRadius(10),
                Padding = new Thickness(12, 8),
                Width = 170,
                Child = new StackPanel
                {
                    Spacing = 3,
                    Children =
                    {
                        new Grid
                        {
                            ColumnDefinitions = new ColumnDefinitions("*,Auto"),
                            Children = { Ui.T($"#{job.JobId} · {tag}", 11, Ui.Muted, FontWeight.SemiBold), WithColumn(cancel, 1) }
                        },
                        new TextBlock { Text = job.DocumentName, FontWeight = FontWeight.SemiBold, FontSize = 13, TextTrimming = TextTrimming.CharacterEllipsis },
                        Ui.T($"{job.Pages} стр.", 12, Ui.Muted)
                    }
                }
            });
            SpoolerVisual.Children.Add(Ui.Arrow());
        }
        if (jobs.Count > 0) SpoolerVisual.Children.Add(Ui.NullTag());

        SpoolerLog.Text = string.Join("\n", _spoolerEvents.Take(5));
    }

    private static Control WithColumn(Control c, int col)
    {
        Grid.SetColumn(c, col);
        return c;
    }

    private void SpoolerEvent(string text)
    {
        _spoolerEvents.Insert(0, $"{DateTime.Now:HH:mm:ss}  {text}");
        RenderSpooler();
    }

    private void OnSpoolerAdd(object? sender, RoutedEventArgs e)
    {
        string doc = (SpoolerDocNameBox.Text ?? "").Trim();
        if (doc.Length == 0) doc = "Документ.pdf";
        if (!int.TryParse(SpoolerPagesBox.Text, out int pages) || pages <= 0) pages = 1;
        int priority = SpoolerPriorityCombo.SelectedIndex + 1;
        var job = _spooler.EnqueueJob(doc, pages, priority < 1 ? 2 : priority);
        SpoolerEvent($"Добавлено задание #{job.JobId} «{job.DocumentName}» ({job.PriorityText.ToLower()}).");
    }

    private void OnSpoolerPrintNext(object? sender, RoutedEventArgs e)
    {
        var job = _spooler.PrintNext();
        SpoolerEvent(job == null ? "Очередь пуста — печатать нечего." : $"Напечатано задание #{job.JobId} «{job.DocumentName}», {job.Pages} стр.");
    }

    private void OnSpoolerCancel(object? sender, RoutedEventArgs e)
    {
        if (sender is Button { Tag: int id } && _spooler.CancelJob(id))
            SpoolerEvent($"Задание #{id} отменено (узел удалён из середины очереди).");
    }

    private void RenderTrie()
    {
        string prefix = TriePrefixBox.Text ?? "";
        var words = _trie.Autocomplete(prefix);
        TrieCountText.Text = $"Слов в дереве: {_trie.WordCount} · найдено по префиксу: {words.Count}";
        TrieResults.Children.Clear();
        if (words.Count == 0)
            TrieResults.Children.Add(Ui.Placeholder("ничего не найдено"));
        foreach (var w in words.Take(40))
        {
            var b = new Button { Content = w, Classes = { "ghost", "small" }, Margin = new Thickness(0, 0, 6, 6) };
            b.Click += (_, _) => TriePrefixBox.Text = w;
            TrieResults.Children.Add(b);
        }
        DrawTrie(prefix);
    }

    private void OnTriePrefixChanged(object? sender, TextChangedEventArgs e)
    {
        if (TrieCanvas != null) RenderTrie();
    }

    /// <summary>
    /// Рисует путь от корня по буквам префикса и всё поддерево под ним.
    /// Дерево растёт слева направо: столбец — глубина, строка — порядок листьев.
    /// </summary>
    private void DrawTrie(string prefix)
    {
        const double colW = 46, rowH = 38, nodeD = 30, pad = 8;
        TrieCanvas.Children.Clear();
        prefix = prefix.Trim().ToLowerInvariant();

        // Путь префикса: корень и узлы его букв (обрывается, если буквы нет)
        var path = new List<(char? Ch, TrieNode Node)> { (null, _trie.Root) };
        bool found = true;
        foreach (char ch in prefix)
        {
            if (!path[^1].Node.Children.TryGetValue(ch, out var next)) { found = false; break; }
            path.Add((ch, next));
        }

        var pos = new List<(char? Ch, TrieNode Node, double X, double Y, bool OnPath, string Word, bool Leaf)>();
        var edges = new List<(int From, int To)>();
        int leafRow = 0;

        // Узлы поддерева: возвращает индекс узла в pos
        int Place(char? ch, TrieNode node, int depth, string word, bool onPath, int pathIndex)
        {
            int self = pos.Count;
            pos.Add((ch, node, 0, 0, onPath, word, false));

            var kids = new List<int>();
            if (onPath && pathIndex + 1 < path.Count)
            {
                var (nc, nn) = path[pathIndex + 1];
                kids.Add(Place(nc, nn, depth + 1, word + nc, true, pathIndex + 1));
            }
            else if (!onPath || (found && pathIndex == path.Count - 1))
            {
                foreach (var kv in node.Children.OrderBy(k => k.Key))
                    kids.Add(Place(kv.Key, kv.Value, depth + 1, word + kv.Key, false, -1));
            }

            foreach (var k in kids) edges.Add((self, k));
            double y = kids.Count == 0
                ? leafRow++ * rowH
                : (pos[kids[0]].Y + pos[kids[^1]].Y) / 2;
            pos[self] = (ch, node, depth * colW, y, onPath, word, kids.Count == 0);
            return self;
        }
        Place(null, _trie.Root, 0, "", true, 0);

        double maxX = 0, maxY = 0;
        foreach (var (from, to) in edges)
        {
            var a = pos[from];
            var b = pos[to];
            TrieCanvas.Children.Add(new Line
            {
                StartPoint = new Point(pad + a.X + nodeD, pad + a.Y + nodeD / 2),
                EndPoint = new Point(pad + b.X, pad + b.Y + nodeD / 2),
                Stroke = Ui.Br(b.OnPath ? Ui.Accent : Ui.MutedLight),
                StrokeThickness = b.OnPath ? 2 : 1.4
            });
        }

        foreach (var p in pos)
        {
            bool root = p.Ch == null;
            bool end = p.Node.IsEndOfWord;
            var circle = new Border
            {
                Width = nodeD,
                Height = nodeD,
                CornerRadius = new CornerRadius(nodeD / 2),
                Background = Ui.Br(p.OnPath && !root ? Ui.Accent : root ? Ui.RootBg : end ? Ui.AccentSoft : Ui.NodeBg),
                BorderBrush = Ui.Br(end ? Ui.AccentDark : p.OnPath && !root ? Ui.Accent : Ui.MutedLight),
                BorderThickness = new Thickness(end ? 2.5 : 1.5),
                Child = new TextBlock
                {
                    Text = root ? "·" : p.Ch.ToString(),
                    FontSize = 14,
                    FontWeight = FontWeight.SemiBold,
                    Foreground = Ui.Br(p.OnPath && !root ? "#FFFFFF" : Ui.Text),
                    HorizontalAlignment = HorizontalAlignment.Center,
                    VerticalAlignment = VerticalAlignment.Center
                }
            };
            ToolTip.SetTip(circle, root ? "корень" : end ? $"конец слова «{p.Word}»" : $"префикс «{p.Word}»");
            Canvas.SetLeft(circle, pad + p.X);
            Canvas.SetTop(circle, pad + p.Y);
            TrieCanvas.Children.Add(circle);

            double right = p.X + nodeD;
            if (p.Leaf && end && !p.OnPath)
            {
                var word = Ui.T(p.Word, 12, Ui.Muted);
                Canvas.SetLeft(word, pad + p.X + nodeD + 8);
                Canvas.SetTop(word, pad + p.Y + 7);
                TrieCanvas.Children.Add(word);
                right += 8 + p.Word.Length * 8;
            }
            maxX = Math.Max(maxX, right);
            maxY = Math.Max(maxY, p.Y + nodeD);
        }

        if (!found)
        {
            char missing = prefix[path.Count - 1];
            string text = path.Count == 1
                ? $"ни одно слово не начинается на «{missing}»"
                : $"после «{prefix[..(path.Count - 1)]}» нет буквы «{missing}»";
            var miss = Ui.T(text, 12, Ui.Danger);
            Canvas.SetLeft(miss, pad + path.Count * colW);
            Canvas.SetTop(miss, pad + pos[^1].Y + 7);
            TrieCanvas.Children.Add(miss);
            maxX = Math.Max(maxX, path.Count * colW + 320);
        }

        TrieCanvas.Width = maxX + pad * 2;
        TrieCanvas.Height = maxY + pad * 2;
    }

    private void OnTrieNewWordKeyDown(object? sender, KeyEventArgs e)
    {
        if (e.Key == Key.Enter) OnTrieInsert(sender, e);
    }

    private void OnTrieInsert(object? sender, RoutedEventArgs e)
    {
        string w = (TrieNewWordBox.Text ?? "").Trim();
        if (w.Length == 0) return;
        _trie.Insert(w);
        RenderTrie();
    }

    // =====================================================================
    // ЧАСТЬ 4. СВЯЗНЫЙ СПИСОК
    // =====================================================================
    private void RenderList()
    {
        ListVisual.Children.Clear();
        var items = _list.ToList();
        ListCountText.Text = $"элементов: {items.Count}";
        ListVisual.Children.Add(Ui.T("L", 14, Ui.Accent, FontWeight.Bold, mono: true));
        ListVisual.Children.Add(Ui.Arrow());
        for (int i = 0; i < items.Count && i < 80; i++)
        {
            var col = new StackPanel { Spacing = 3 };
            col.Children.Add(Ui.Node(items[i].ToString()));
            var idx = Ui.T((i + 1).ToString(), 11, Ui.MutedLight);
            idx.HorizontalAlignment = HorizontalAlignment.Center;
            col.Children.Add(idx);
            ListVisual.Children.Add(col);
            ListVisual.Children.Add(new TextBlock { Text = "→", FontSize = 16, Foreground = Ui.Br(Ui.MutedLight), Margin = new Thickness(6, 6, 6, 0) });
        }
        if (items.Count > 80) ListVisual.Children.Add(Ui.T($"… ещё {items.Count - 80}  →", 12, Ui.Muted));
        var nullTag = Ui.NullTag();
        nullTag.VerticalAlignment = VerticalAlignment.Top;
        nullTag.Margin = new Thickness(0, 9, 0, 0);
        ListVisual.Children.Add(nullTag);
    }

    private static List<string> Strs(CustomLinkedList l) => l.ToList().Select(v => v.ToString()).ToList();

    /// <summary>
    /// Добавляет запись в историю. beforeMarks / afterMarks — индексы затронутых узлов (с нуля)
    /// в цепочке «было» и в цепочке «стало»; removed — в «было» отмечены удалённые узлы (красным).
    /// </summary>
    private void ListHistoryAdd(string title, string message, List<string>? before = null,
        (string Label, List<string> Items)[]? after = null, bool error = false,
        IEnumerable<int>? beforeMarks = null, IEnumerable<int>? afterMarks = null, bool removed = false)
    {
        var panel = new StackPanel { Spacing = 8 };
        panel.Children.Add(Ui.T(title, 13, error ? Ui.Danger : Ui.Text, FontWeight.SemiBold, wrap: true));
        if (message.Length > 0)
            panel.Children.Add(Ui.T(message, 13, error ? Ui.Danger : Ui.AccentDark, wrap: true));
        if (before != null)
        {
            panel.Children.Add(Ui.T("было", 11, Ui.Muted, FontWeight.Medium));
            panel.Children.Add(Ui.Chain(before, "L", compact: true,
                highlight: beforeMarks?.ToHashSet(), highlightColor: removed ? Ui.Danger : Ui.Accent));
        }
        if (after != null)
            foreach (var (label, items) in after)
            {
                panel.Children.Add(Ui.T(label, 11, Ui.Muted, FontWeight.Medium));
                panel.Children.Add(Ui.Chain(items, label.StartsWith("стало") ? "L" : label.Split(' ')[0], compact: true,
                    highlight: label.Contains("стало") ? afterMarks?.ToHashSet() : null));
            }

        ListHistory.Children.Insert(0, new Border
        {
            Classes = { "well" },
            Background = Ui.Br(error ? Ui.DangerSoft : Ui.WellBg),
            BorderBrush = Ui.Br(error ? Ui.DangerBorder : Ui.LineWell),
            Child = panel
        });
        while (ListHistory.Children.Count > 12) ListHistory.Children.RemoveAt(ListHistory.Children.Count - 1);
        RenderList();
    }

    /// <summary>
    /// Выполняет изменяющую операцию, фиксируя состояние «было / стало».
    /// marks по спискам «было» и «стало» возвращает индексы узлов для подсветки.
    /// </summary>
    private void ListOp(string title, Func<string> action, bool needNonEmpty = true,
        Func<List<string>, List<string>, (IEnumerable<int>? Before, IEnumerable<int>? After)>? marks = null,
        bool removed = false)
    {
        var before = Strs(_list);
        if (needNonEmpty && _list.IsEmpty)
        {
            ListHistoryAdd(title, "Список L пуст — по условию он должен быть непустым.", error: true);
            return;
        }
        try
        {
            string msg = action();
            var after = Strs(_list);
            // если список не изменился, ничего не подсвечиваем
            IEnumerable<int>? beforeMarks = null, afterMarks = null;
            if (marks != null && !before.SequenceEqual(after))
                (beforeMarks, afterMarks) = marks(before, after);
            ListHistoryAdd(title, msg, before, new[] { ("стало", after) },
                beforeMarks: beforeMarks, afterMarks: afterMarks, removed: removed);
        }
        catch (Exception ex)
        {
            ListHistoryAdd(title, ex.Message, error: true);
        }
    }

    private static int ReadInt(TextBox box, string name)
    {
        if (!int.TryParse((box.Text ?? "").Trim(), out int v))
            throw new FormatException($"В поле «{name}» должно быть целое число.");
        return v;
    }

    private void OnListSet(object? sender, RoutedEventArgs e)
    {
        string text = ListInitBox.Text ?? "";
        var bad = text.Split(new[] { ' ', ',', ';', '\t', '\r', '\n' }, StringSplitOptions.RemoveEmptyEntries)
            .Where(p => !int.TryParse(p, out _)).ToList();
        _list = CustomLinkedList.FromString(text);
        ListHistoryAdd("Задан новый список L",
            bad.Count > 0 ? $"Пропущены нечисловые значения: {string.Join(", ", bad)}" : "",
            after: new[] { ("стало", Strs(_list)) });
    }

    private void OnListSortedPreset(object? sender, RoutedEventArgs e)
    {
        ListInitBox.Text = "10 20 20 30 40 50";
        OnListSet(sender, e);
    }

    private void OnListRandom(object? sender, RoutedEventArgs e)
    {
        var rnd = new Random();
        ListInitBox.Text = string.Join(" ", Enumerable.Range(0, 8).Select(_ => rnd.Next(1, 10) * 10));
        OnListSet(sender, e);
    }

    private void OnListHistoryClear(object? sender, RoutedEventArgs e) => ListHistory.Children.Clear();

    private void OnFn1(object? sender, RoutedEventArgs e) =>
        ListOp("1. Переворот списка", () => { _list.Reverse(); return "Ссылки Next развёрнуты в обратную сторону."; }, needNonEmpty: false,
            marks: (before, after) => (null, Enumerable.Range(0, after.Count)));

    private void OnFn2a(object? sender, RoutedEventArgs e) =>
        ListOp("2. Последний элемент → в начало", () => { _list.MoveLastToFirst(); return ""; },
            marks: (before, after) => (new[] { before.Count - 1 }, new[] { 0 }));

    private void OnFn2b(object? sender, RoutedEventArgs e) =>
        ListOp("2. Первый элемент → в конец", () => { _list.MoveFirstToLast(); return ""; },
            marks: (before, after) => (new[] { 0 }, new[] { before.Count - 1 }));

    private void OnFn3(object? sender, RoutedEventArgs e)
    {
        int n = _list.CountDistinct();
        ListHistoryAdd("3. Количество различных элементов", $"Различных элементов: {n} (всего элементов: {_list.Count}).",
            after: new[] { ("список L", Strs(_list)) });
    }

    private void OnFn4a(object? sender, RoutedEventArgs e) =>
        ListOp("4. Удаление неуникальных (оставить по одному)", () => { _list.RemoveDuplicatesKeepFirst(); return "Повторные вхождения удалены, первые вхождения остались."; }, false,
            marks: (before, after) => (Enumerable.Range(0, before.Count).Where(i => before.IndexOf(before[i]) < i), null),
            removed: true);

    private void OnFn4b(object? sender, RoutedEventArgs e) =>
        ListOp("4. Удаление неуникальных (все повторяющиеся)", () => { _list.RemoveAllNonUniqueStrict(); return "Удалены все значения, встречавшиеся более одного раза."; }, false,
            marks: (before, after) => (Enumerable.Range(0, before.Count).Where(i => before.Count(v => v == before[i]) > 1), null),
            removed: true);

    private void OnFn5(object? sender, RoutedEventArgs e)
    {
        int x = 0;
        ListOp("5. Вставка списка в себя после x", () =>
        {
            x = ReadInt(Fn5X, "x");
            return _list.InsertSelfAfterFirstX(x)
                ? $"Копия L вставлена после первого вхождения {x}."
                : throw new InvalidOperationException($"Число {x} не найдено — список не изменился.");
        }, marks: (before, after) =>
        {
            // k — первое x; в «стало» за ним идёт вставленная копия k+1 … k+n
            int k = before.IndexOf(x.ToString());
            return (new[] { k }, Enumerable.Range(k, before.Count + 1));
        });
    }

    private void OnFn6(object? sender, RoutedEventArgs e)
    {
        int v = 0;
        ListOp("6. Вставка E в упорядоченный список", () =>
        {
            v = ReadInt(Fn6E, "E");
            _list.InsertOrdered(v);
            return $"Элемент {v} вставлен с сохранением неубывания.";
        }, marks: (before, after) =>
        {
            // E встаёт в начало, если E ≤ первого, иначе после всех элементов ≤ E
            int pos = v <= int.Parse(before[0]) ? 0 : before.Count(s => int.Parse(s) <= v);
            return (null, new[] { pos });
        });
    }

    private void OnFn7(object? sender, RoutedEventArgs e)
    {
        int v = 0;
        ListOp("7. Удаление всех элементов E", () =>
        {
            v = ReadInt(Fn7E, "E");
            int removed = _list.RemoveAll(v);
            return removed > 0 ? $"Удалено элементов {v}: {removed}." : $"Элементов {v} в списке нет.";
        }, false,
            marks: (before, after) => (Enumerable.Range(0, before.Count).Where(i => before[i] == v.ToString()), null),
            removed: true);
    }

    private void OnFn8(object? sender, RoutedEventArgs e)
    {
        int v = 0;
        ListOp("8. Вставка F перед первым E", () =>
        {
            int f = ReadInt(Fn8F, "F");
            v = ReadInt(Fn8E, "E");
            return _list.InsertBeforeFirst(v, f)
                ? $"{f} вставлен перед первым вхождением {v}."
                : throw new InvalidOperationException($"Элемент {v} не входит в L — вставка не выполнена.");
        }, false, marks: (before, after) =>
        {
            // k — первое E; в «стало» на месте k стоит вставленный F
            int k = before.IndexOf(v.ToString());
            return (new[] { k }, new[] { k });
        });
    }

    private async void OnListsOpenFile(object? sender, RoutedEventArgs e)
    {
        var path = await PickTextFile("Файл со списком E");
        if (path == null) return;
        _listsFile = path;
        LoadFileInto(path, ListsFileBox, ListsFilePath);
    }

    private void OnListsSaveFile(object? sender, RoutedEventArgs e)
    {
        File.WriteAllText(_listsFile, ListsFileBox.Text ?? "");
        ListsFilePath.Text = $"{_listsFile} — сохранено";
    }

    private void OnFn9(object? sender, RoutedEventArgs e)
    {
        try
        {
            // L — текущий список, из файла считывается только список E
            File.WriteAllText(_listsFile, ListsFileBox.Text ?? "");
            var lines = File.ReadAllLines(_listsFile).Where(l => l.Trim().Length > 0).ToArray();
            if (lines.Length == 0)
                throw new InvalidDataException("Файл пуст: в нём должен быть список E.");

            var listE = CustomLinkedList.FromString(lines[0]);
            var before = Strs(_list);
            var eItems = Strs(listE);
            _list.AppendList(listE);
            ListInitBox.Text = string.Join(" ", _list.ToList());
            ListHistoryAdd("9. Дописать к L список E (из файла)", $"Из файла считан список E ({eItems.Count} эл.).",
                before, new[] { ("E из файла", eItems), ("стало L + E", Strs(_list)) },
                afterMarks: Enumerable.Range(before.Count, eItems.Count));
        }
        catch (Exception ex)
        {
            ListHistoryAdd("9. Дописать к L список E (из файла)", ex.Message, error: true);
        }
    }

    private void OnFn10(object? sender, RoutedEventArgs e)
    {
        try
        {
            int x = ReadInt(Fn10X, "число");
            var before = Strs(_list);
            var second = _list.SplitByFirst(x);
            bool found = !second.IsEmpty || _list.ToList().Contains(x);
            var l1 = Strs(_list);
            // первое x в «было» и последний узел L1 (это x); если список не изменился, не подсвечиваем
            bool changed = found && !before.SequenceEqual(l1);
            ListHistoryAdd("10. Разбиение по первому вхождению",
                found ? $"Список разрезан после первого вхождения {x}. L1 остаётся текущим списком L."
                      : $"Числа {x} нет: первый список не изменился, второй пуст.",
                before, new[] { ("L1 (стало)", l1), ("L2", Strs(second)) },
                beforeMarks: changed ? new[] { before.IndexOf(x.ToString()) } : null,
                afterMarks: changed ? new[] { l1.Count - 1 } : null);
        }
        catch (Exception ex)
        {
            ListHistoryAdd("10. Разбиение по первому вхождению", ex.Message, error: true);
        }
    }

    private void OnFn11(object? sender, RoutedEventArgs e) =>
        ListOp("11. Удвоение списка", () => { _list.DuplicateSelf(); return "В конец приписана копия списка."; }, false,
            marks: (before, after) => (null, Enumerable.Range(before.Count, before.Count)));

    private void OnFn12(object? sender, RoutedEventArgs e)
    {
        int a = 0, b = 0;
        ListOp("12. Обмен двух элементов", () =>
        {
            a = ReadInt(Fn12A, "№1");
            b = ReadInt(Fn12B, "№2");
            _list.SwapAt(a, b);
            return a == b ? "Номера совпадают — список не изменился." : $"Узлы №{a} и №{b} поменялись местами (переставлены ссылки).";
        }, marks: (before, after) => (new[] { a - 1, b - 1 }, new[] { a - 1, b - 1 }));
    }

    // =====================================================================
    // ЧАСТЬ 4. БИНАРНОЕ ДЕРЕВО
    // =====================================================================
    private void OnBuildTree(object? sender, RoutedEventArgs e) => BuildTree();

    private void OnTreeKeyDown(object? sender, KeyEventArgs e)
    {
        if (e.Key == Key.Enter) BuildTree();
    }

    private void BuildTree()
    {
        TreeCanvas.Children.Clear();
        TreeTraversals.Children.Clear();
        try
        {
            var root = SerializedBinaryTree.ParsePreOrder(TreeInputBox.Text ?? "");
            TreeError.IsVisible = false;
            if (root == null)
            {
                TreeCanvas.Width = 200; TreeCanvas.Height = 40;
                TreeCanvas.Children.Add(Ui.Placeholder("дерево пустое (NULL)"));
                return;
            }
            DrawTree(root);

            var pre = new List<string>(); var ino = new List<string>(); var post = new List<string>();
            void Walk(BinaryTreeNode? n)
            {
                if (n == null) return;
                pre.Add(n.Value.ToString());
                Walk(n.Left);
                ino.Add(n.Value.ToString());
                Walk(n.Right);
                post.Add(n.Value.ToString());
            }
            Walk(root);

            // Обход в ширину — на своей очереди из части 2
            var bfs = new List<string>();
            var q = new CustomQueue<BinaryTreeNode>();
            q.Enqueue(root);
            while (!q.IsEmpty())
            {
                var n = q.Dequeue();
                bfs.Add(n.Value.ToString());
                if (n.Left != null) q.Enqueue(n.Left);
                if (n.Right != null) q.Enqueue(n.Right);
            }

            int Height(BinaryTreeNode? n) => n == null ? 0 : 1 + Math.Max(Height(n.Left), Height(n.Right));
            int Leaves(BinaryTreeNode? n) => n == null ? 0 : n.Left == null && n.Right == null ? 1 : Leaves(n.Left) + Leaves(n.Right);

            var stats = new WrapPanel();
            stats.Children.Add(Ui.Stat("Узлов", pre.Count.ToString()));
            stats.Children.Add(Ui.Stat("Листьев", Leaves(root).ToString()));
            stats.Children.Add(Ui.Stat("Высота", Height(root).ToString()));
            TreeTraversals.Children.Add(stats);

            TreeTraversals.Children.Add(Ui.Table(new[] { "Обход", "Порядок узлов" }, "260,*", new List<Control[]>
            {
                new Control[] { Ui.Cell("Прямой (корень → Л → П)", bold: true), Ui.Cell(string.Join("  ", pre), mono: true) },
                new Control[] { Ui.Cell("Симметричный (Л → корень → П)", bold: true), Ui.Cell(string.Join("  ", ino), mono: true) },
                new Control[] { Ui.Cell("Обратный (Л → П → корень)", bold: true), Ui.Cell(string.Join("  ", post), mono: true) },
                new Control[] { Ui.Cell("В ширину (по уровням, своя очередь)", bold: true), Ui.Cell(string.Join("  ", bfs), mono: true) },
            }));
        }
        catch (Exception ex)
        {
            TreeError.Text = ex.Message;
            TreeError.IsVisible = true;
            TreeCanvas.Width = 0; TreeCanvas.Height = 0;
        }
    }

    private void DrawTree(BinaryTreeNode root)
    {
        const double nodeW = 64, nodeH = 54, gapX = 18, levelH = 96, pad = 12;
        var pos = new Dictionary<BinaryTreeNode, Point>();
        int order = 0, maxDepth = 0;

        // x — по номеру в симметричном обходе, y — по глубине
        void Layout(BinaryTreeNode? n, int depth)
        {
            if (n == null) return;
            Layout(n.Left, depth + 1);
            pos[n] = new Point(pad + order++ * (nodeW + gapX), pad + depth * levelH);
            maxDepth = Math.Max(maxDepth, depth);
            Layout(n.Right, depth + 1);
        }
        Layout(root, 0);

        TreeCanvas.Width = pad * 2 + order * (nodeW + gapX) - gapX;
        TreeCanvas.Height = pad * 2 + maxDepth * levelH + nodeH;

        // Сначала рёбра, чтобы узлы рисовались поверх
        foreach (var (node, p) in pos)
        {
            void Edge(BinaryTreeNode? child, double fromX)
            {
                if (child == null) return;
                var c = pos[child];
                TreeCanvas.Children.Add(new Line
                {
                    StartPoint = new Point(fromX, p.Y + nodeH - 13),
                    EndPoint = new Point(c.X + nodeW / 2, c.Y),
                    Stroke = Ui.Br(Ui.Muted),
                    StrokeThickness = 1.6
                });
            }
            Edge(node.Left, p.X + nodeW / 4);
            Edge(node.Right, p.X + nodeW * 3 / 4);
        }

        foreach (var (node, p) in pos)
        {
            Control Half(BinaryTreeNode? child, bool left)
            {
                var cell = new Border
                {
                    BorderBrush = Ui.Br(Ui.NodeBorder),
                    BorderThickness = new Thickness(left ? 0 : 1, 1, 0, 0),
                    Child = child != null
                        ? new Ellipse { Width = 7, Height = 7, Fill = Ui.Br(Ui.NodeText), HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center }
                        : new TextBlock { Text = "NULL", FontSize = 8, Foreground = Ui.Br(Ui.MutedLight), HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center }
                };
                Grid.SetColumn(cell, left ? 0 : 1);
                return cell;
            }

            var box = new Border
            {
                Width = nodeW,
                Height = nodeH,
                Background = Ui.Br(Ui.NodeBg),
                BorderBrush = Ui.Br(Ui.TreeNodeBorder),
                BorderThickness = new Thickness(1.5),
                CornerRadius = new CornerRadius(8),
                ClipToBounds = true,
                Child = new Grid
                {
                    RowDefinitions = new RowDefinitions("*,20"),
                    Children =
                    {
                        new TextBlock { Text = node.Value.ToString(), FontSize = 17, FontWeight = FontWeight.Bold, Foreground = Ui.Br(Ui.NodeText), HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center },
                        WithRow(new Grid { ColumnDefinitions = new ColumnDefinitions("*,*"), Children = { Half(node.Left, true), Half(node.Right, false) } }, 1)
                    }
                }
            };
            Canvas.SetLeft(box, p.X);
            Canvas.SetTop(box, p.Y);
            TreeCanvas.Children.Add(box);
        }
    }

    private static Control WithRow(Control c, int row)
    {
        Grid.SetRow(c, row);
        return c;
    }
}
