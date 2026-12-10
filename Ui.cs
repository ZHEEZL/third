using System;
using System.Collections.Generic;
using System.Linq;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.Documents;
using Avalonia.Layout;
using Avalonia.Media;
using Avalonia.Styling;

namespace third;

/// <summary>Небольшой набор фабрик для визуализации структур и таблиц.</summary>
public static class Ui
{
    private static readonly Dictionary<string, IBrush> BrushCache = new();
    public static readonly FontFamily Mono = new("avares://third/Assets/Fonts#Roboto");

    public static bool IsDark => Application.Current?.ActualThemeVariant == ThemeVariant.Dark;

    public static string Text => IsDark ? "#F1F5F9" : "#0F172A";
    public static string Muted => IsDark ? "#94A3B8" : "#64748B";
    public static string MutedLight => IsDark ? "#64748B" : "#94A3B8";
    public static string Line => IsDark ? "#263248" : "#E3E7EF";
    public static string LineWell => IsDark ? "#2D3A52" : "#E8ECF2";
    public static string Surface => IsDark ? "#161F30" : "#FFFFFF";
    public static string WellBg => IsDark ? "#1E293B" : "#F8FAFC";
    public static string HeaderText => IsDark ? "#CBD5E1" : "#475569";
    public static string Accent => IsDark ? "#6366F1" : "#4F46E5";
    public static string AccentDark => IsDark ? "#A5B4FC" : "#3730A3";
    public static string AccentSoft => IsDark ? "#1E2547" : "#EEF2FF";
    public static string Danger => IsDark ? "#F87171" : "#B91C1C";
    public static string DangerSoft => IsDark ? "#3B181E" : "#FEF2F2";
    public static string DangerBorder => IsDark ? "#7F1D1D" : "#FECACA";
    public static string Success => IsDark ? "#34D399" : "#047857";
    public static string Warn => IsDark ? "#FBBF24" : "#B45309";
    public static string WarnSoft => IsDark ? "#3A2C12" : "#FEF3C7";
    public static string NodeBg => IsDark ? "#1E293B" : "#FFFFFF";
    public static string NodeBorder => IsDark ? "#6366F1" : "#A5B4FC";
    public static string NodeText => IsDark ? "#E0E7FF" : "#1E1B4B";
    public static string Teal => IsDark ? "#2DD4BF" : "#14B8A6";
    public static string TealText => IsDark ? "#2DD4BF" : "#0F766E";
    public static string TealSoft => IsDark ? "#134E4A" : "#CCFBF1";
    public static string TealBorder => IsDark ? "#14B8A6" : "#5EEAD4";
    public static string SlateBorder => IsDark ? "#475569" : "#CBD5E1";
    public static string RootBg => IsDark ? "#334155" : "#E2E8F0";
    public static string TreeNodeBorder => IsDark ? "#818CF8" : "#6366F1";

    public static IBrush Br(string hex)
    {
        if (!BrushCache.TryGetValue(hex, out var b))
        {
            b = new SolidColorBrush(Color.Parse(hex));
            BrushCache[hex] = b;
        }
        return b;
    }

    public static TextBlock T(string text, double size = 13, string? color = null,
        FontWeight? weight = null, bool mono = false, bool wrap = false)
    {
        var tb = new TextBlock
        {
            Text = text,
            FontSize = size,
            Foreground = Br(color ?? Text),
            FontWeight = weight ?? FontWeight.Normal,
            VerticalAlignment = VerticalAlignment.Center,
            TextWrapping = wrap ? TextWrapping.Wrap : TextWrapping.NoWrap
        };
        if (mono) tb.FontFamily = Mono;
        return tb;
    }

    /// <summary>Узел структуры: прямоугольник со значением.</summary>
    public static Border Node(string text, bool highlight = false, double minWidth = 44, double fontSize = 14,
        string? bg = null, string? border = null)
    {
        return new Border
        {
            MinWidth = minWidth,
            Padding = new Thickness(10, 6),
            CornerRadius = new CornerRadius(8),
            BorderThickness = new Thickness(1.5),
            Background = Br(bg ?? (highlight ? Accent : NodeBg)),
            BorderBrush = Br(border ?? (highlight ? Accent : NodeBorder)),
            VerticalAlignment = VerticalAlignment.Center,
            Child = new TextBlock
            {
                Text = text,
                FontFamily = Mono,
                FontSize = fontSize,
                FontWeight = FontWeight.SemiBold,
                Foreground = Br(highlight ? "#FFFFFF" : NodeText),
                HorizontalAlignment = HorizontalAlignment.Center,
                TextTrimming = TextTrimming.CharacterEllipsis,
                MaxWidth = 220
            }
        };
    }

    public static TextBlock Arrow(string glyph = "→") =>
        new()
        {
            Text = glyph,
            FontSize = 16,
            Foreground = Br(MutedLight),
            Margin = new Thickness(6, 0),
            VerticalAlignment = VerticalAlignment.Center
        };

    public static TextBlock NullTag() => T("NULL", 12, MutedLight, FontWeight.SemiBold, mono: true);

    public static TextBlock Placeholder(string text) => T(text, 13, MutedLight);

    /// <summary>
    /// Цепочка узлов списка: [a] → [b] → … → NULL.
    /// highlight — индексы узлов (с нуля), которые выделяются цветом highlightColor.
    /// </summary>
    public static Control Chain(IReadOnlyList<string> items, string? headLabel = "L", int max = 60, bool compact = false,
        ICollection<int>? highlight = null, string? highlightColor = null)
    {
        highlightColor ??= Accent;
        var wrap = new WrapPanel { Orientation = Orientation.Horizontal };
        if (headLabel != null)
        {
            wrap.Children.Add(T(headLabel, compact ? 12 : 13, Muted, FontWeight.SemiBold, mono: true));
            wrap.Children.Add(Arrow());
        }
        int shown = Math.Min(items.Count, max);
        for (int i = 0; i < shown; i++)
        {
            bool hl = highlight != null && highlight.Contains(i);
            var node = Node(items[i], highlight: hl, minWidth: compact ? 30 : 44, fontSize: compact ? 12 : 14,
                bg: hl ? highlightColor : null, border: hl ? highlightColor : null);
            if (compact) node.Padding = new Thickness(7, 3);
            node.Margin = new Thickness(0, 3);
            wrap.Children.Add(node);
            wrap.Children.Add(Arrow());
        }
        if (items.Count > shown)
        {
            wrap.Children.Add(T($"… ещё {items.Count - shown}", 12, Muted));
            wrap.Children.Add(Arrow());
        }
        wrap.Children.Add(NullTag());
        return wrap;
    }

    /// <summary>Плашка со значением для блока статистики.</summary>
    public static Border Stat(string label, string value, string? valueColor = null)
    {
        return new Border
        {
            Background = Br(WellBg),
            BorderBrush = Br(LineWell),
            BorderThickness = new Thickness(1),
            CornerRadius = new CornerRadius(10),
            Padding = new Thickness(14, 8),
            Margin = new Thickness(0, 0, 10, 0),
            Child = new StackPanel
            {
                Spacing = 2,
                Children =
                {
                    T(label, 11, Muted, FontWeight.Medium),
                    T(value, 17, valueColor ?? Text, FontWeight.Bold)
                }
            }
        };
    }

    public static TextBlock Cell(string text, string? color = null, bool mono = false, bool bold = false,
        bool right = false, bool wrap = true)
    {
        var tb = T(text, 13, color ?? Text, bold ? FontWeight.SemiBold : FontWeight.Normal, mono, wrap);
        tb.HorizontalAlignment = right ? HorizontalAlignment.Right : HorizontalAlignment.Left;
        tb.TextAlignment = right ? TextAlignment.Right : TextAlignment.Left;
        return tb;
    }

    /// <summary>
    /// Таблица на Grid. widths — например "60,120,*,2*". rowBackgrounds — фон строк (null = обычный).
    /// </summary>
    public static Control Table(string[] headers, string widths, IList<Control[]> rows,
        IList<string?>? rowBackgrounds = null, bool[]? rightAlign = null)
    {
        int cols = headers.Length;
        var grid = new Grid { ColumnDefinitions = new ColumnDefinitions(widths) };

        grid.RowDefinitions.Add(new RowDefinition(GridLength.Auto));
        var headBg = new Border { Background = Br(WellBg) };
        Grid.SetColumnSpan(headBg, cols);
        grid.Children.Add(headBg);
        for (int c = 0; c < cols; c++)
        {
            bool r = rightAlign != null && c < rightAlign.Length && rightAlign[c];
            var h = T(headers[c], 12, HeaderText, FontWeight.SemiBold, wrap: true);
            h.Margin = new Thickness(12, 9);
            h.HorizontalAlignment = r ? HorizontalAlignment.Right : HorizontalAlignment.Left;
            h.TextAlignment = r ? TextAlignment.Right : TextAlignment.Left;
            Grid.SetColumn(h, c);
            grid.Children.Add(h);
        }

        for (int i = 0; i < rows.Count; i++)
        {
            int row = i + 1;
            grid.RowDefinitions.Add(new RowDefinition(GridLength.Auto));
            var bg = new Border
            {
                BorderBrush = Br(Line),
                BorderThickness = new Thickness(0, 1, 0, 0),
                Background = rowBackgrounds != null && i < rowBackgrounds.Count && rowBackgrounds[i] != null
                    ? Br(rowBackgrounds[i]!)
                    : Brushes.Transparent
            };
            Grid.SetRow(bg, row);
            Grid.SetColumnSpan(bg, cols);
            grid.Children.Add(bg);

            for (int c = 0; c < cols && c < rows[i].Length; c++)
            {
                var cell = rows[i][c];
                cell.Margin = new Thickness(12, 7);
                cell.VerticalAlignment = VerticalAlignment.Center;
                bool r = rightAlign != null && c < rightAlign.Length && rightAlign[c];
                if (r) cell.HorizontalAlignment = HorizontalAlignment.Right;
                Grid.SetRow(cell, row);
                Grid.SetColumn(cell, c);
                grid.Children.Add(cell);
            }
        }

        return new Border
        {
            BorderBrush = Br(Line),
            BorderThickness = new Thickness(1),
            CornerRadius = new CornerRadius(10),
            ClipToBounds = true,
            Child = grid
        };
    }

    /// <summary>Две горизонтальные полосы для сравнения двух времён.</summary>
    public static Control Bars(double a, double b, double max, string? colorA = null, string? colorB = null)
    {
        colorA ??= Accent;
        colorB ??= Teal;
        const double width = 160;
        double wa = max > 0 ? Math.Max(2, a / max * width) : 2;
        double wb = max > 0 ? Math.Max(2, b / max * width) : 2;
        return new StackPanel
        {
            Spacing = 3,
            Width = width,
            Children =
            {
                new Border { Width = wa, Height = 7, CornerRadius = new CornerRadius(4), Background = Br(colorA), HorizontalAlignment = HorizontalAlignment.Left },
                new Border { Width = wb, Height = 7, CornerRadius = new CornerRadius(4), Background = Br(colorB), HorizontalAlignment = HorizontalAlignment.Left }
            }
        };
    }

    public static Control Legend(params (string Color, string Label)[] items)
    {
        var panel = new StackPanel { Orientation = Orientation.Horizontal, Spacing = 16 };
        foreach (var (color, label) in items)
        {
            panel.Children.Add(new StackPanel
            {
                Orientation = Orientation.Horizontal,
                Spacing = 6,
                Children =
                {
                    new Border { Width = 12, Height = 12, CornerRadius = new CornerRadius(3), Background = Br(color), VerticalAlignment = VerticalAlignment.Center },
                    T(label, 12, Muted)
                }
            });
        }
        return panel;
    }

    public static string Ms(double ms) =>
        ms < 10 ? ms.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture)
        : ms < 1000 ? ms.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture)
        : ms.ToString("0", System.Globalization.CultureInfo.InvariantCulture);

    public static string N(int n) => n.ToString("#,0", System.Globalization.CultureInfo.GetCultureInfo("ru-RU"));
}
