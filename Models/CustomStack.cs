using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text;

namespace third.Models;

public class StackNode<T>
{
    public T Value { get; set; }
    public StackNode<T>? Next { get; set; }

    public StackNode(T value, StackNode<T>? next = null)
    {
        Value = value;
        Next = next;
    }
}

/// <summary>
/// Часть 1: стек на базе СВОЕГО односвязного списка (вершина = голова списка).
/// Операции: Push(elem), Pop(), Top(), isEmpty(), Print().
/// </summary>
public class CustomStack<T>
{
    private StackNode<T>? _head;
    private int _count;

    public int Count => _count;

    /// <summary>O(1): новый узел становится головой списка.</summary>
    public void Push(T elem)
    {
        _head = new StackNode<T>(elem, _head);
        _count++;
    }

    /// <summary>O(1): снимает голову списка.</summary>
    public T Pop()
    {
        if (_head == null)
            throw new InvalidOperationException("Стек пуст (невозможно выполнить Pop).");

        T val = _head.Value;
        _head = _head.Next;
        _count--;
        return val;
    }

    /// <summary>O(1): значение головы списка.</summary>
    public T Top()
    {
        if (_head == null)
            throw new InvalidOperationException("Стек пуст (невозможно выполнить Top).");
        return _head.Value;
    }

    /// <summary>O(1).</summary>
    public bool IsEmpty() => _head == null;

    /// <summary>O(N): элементы от вершины к дну.</summary>
    public string Print()
    {
        if (_head == null)
            return "стек пуст";

        var sb = new StringBuilder();
        for (var cur = _head; cur != null; cur = cur.Next)
        {
            sb.Append(cur.Value);
            if (cur.Next != null) sb.Append(' ');
        }
        return sb.ToString();
    }

    public void Clear()
    {
        _head = null;
        _count = 0;
    }

    /// <summary>Элементы снизу вверх (для отрисовки «стакана»).</summary>
    public List<T> ToBottomUpList()
    {
        var list = ToTopDownList();
        list.Reverse();
        return list;
    }

    /// <summary>Элементы сверху вниз (от вершины).</summary>
    public List<T> ToTopDownList()
    {
        var list = new List<T>(_count);
        for (var cur = _head; cur != null; cur = cur.Next)
            list.Add(cur.Value);
        return list;
    }
}

/// <summary>Строка протокола выполнения одной команды из input.txt.</summary>
public record OpRow(int Index, string Command, string Operation, string Result, bool IsError = false);

public record StackBenchmarkResult(string Name, int Ops, string Composition, double ReadMs, double ExecMs)
{
    public double TotalMs => ReadMs + ExecMs;
}

public static class StackCommandProcessor
{
    public static readonly char[] Separators = { ' ', '\t', '\r', '\n' };

    public static string[] Tokenize(string raw) =>
        raw.Split(Separators, StringSplitOptions.RemoveEmptyEntries);

    /// <summary>
    /// Выполняет команды формата input.txt:
    /// 1,elem — Push(elem), 2 — Pop(), 3 — Top(), 4 — isEmpty(), 5 — Print().
    /// Если rows == null, протокол не собирается (режим замеров).
    /// </summary>
    public static double Execute(string[] tokens, CustomStack<string> stack, List<OpRow>? rows)
    {
        var sw = Stopwatch.StartNew();
        int i = 0;
        foreach (var token in tokens)
        {
            i++;
            if (token.StartsWith("1,", StringComparison.Ordinal))
            {
                string elem = token.Substring(2);
                if (elem.Length == 0)
                {
                    rows?.Add(new OpRow(i, token, "Push", "ошибка: не указан элемент", true));
                    continue;
                }
                stack.Push(elem);
                rows?.Add(new OpRow(i, token, $"Push({elem})", $"добавлен «{elem}»"));
                continue;
            }

            switch (token)
            {
                case "1":
                    rows?.Add(new OpRow(i, token, "Push", "ошибка: после 1 нужен «,элемент»", true));
                    break;
                case "2":
                    if (stack.IsEmpty())
                        rows?.Add(new OpRow(i, token, "Pop()", "стек пуст", true));
                    else
                    {
                        string v = stack.Pop();
                        rows?.Add(new OpRow(i, token, "Pop()", $"извлечён «{v}»"));
                    }
                    break;
                case "3":
                    if (stack.IsEmpty())
                        rows?.Add(new OpRow(i, token, "Top()", "стек пуст", true));
                    else
                    {
                        string v = stack.Top();
                        rows?.Add(new OpRow(i, token, "Top()", $"вершина «{v}»"));
                    }
                    break;
                case "4":
                {
                    bool empty = stack.IsEmpty();
                    rows?.Add(new OpRow(i, token, "isEmpty()", empty ? "true" : "false"));
                    break;
                }
                case "5":
                {
                    string p = stack.Print();
                    rows?.Add(new OpRow(i, token, "Print()", p));
                    break;
                }
                default:
                    rows?.Add(new OpRow(i, token, "?", "неизвестная команда", true));
                    break;
            }
        }
        sw.Stop();
        return sw.Elapsed.TotalMilliseconds;
    }

    /// <summary>
    /// Замеры для различных по размеру и составу наборов операций.
    /// Каждый набор записывается в файл, затем считывается и выполняется.
    /// Берётся минимум из нескольких повторов (после прогрева JIT).
    /// </summary>
    public static List<StackBenchmarkResult> RunBenchmarks(string tempFilePath, int repeats = 3)
    {
        var configs = new (string Name, int Count, string Comp, Func<int, Random, string> Gen)[]
        {
            ("Пример из задания", 8, "смешанный", (_, _) => "3 4 1,56 1,7 1,cat 2 5 4"),
            ("Малый", 1_000, "50% Push, 40% Pop, 10% Top/isEmpty", GenBalanced),
            ("Средний", 10_000, "50% Push, 40% Pop, 10% Top/isEmpty", GenBalanced),
            ("Большой", 100_000, "50% Push, 40% Pop, 10% Top/isEmpty", GenBalanced),
            ("Очень большой", 1_000_000, "50% Push, 40% Pop, 10% Top/isEmpty", GenBalanced),
            ("Только Push", 100_000, "100% Push", GenPushOnly),
            ("Только чтение", 100_000, "1 Push, далее Top/isEmpty", GenReadOnly),
            ("Push + Print", 100_000, "70% Push, 30% Pop, Print каждые 1000 оп.", GenPrintHeavy),
        };

        // Прогрев JIT, чтобы первый замер не был завышен
        Execute(Tokenize(GenBalanced(5_000, new Random(1))), new CustomStack<string>(), null);

        var rng = new Random(42);
        var results = new List<StackBenchmarkResult>();
        foreach (var cfg in configs)
        {
            File.WriteAllText(tempFilePath, cfg.Gen(cfg.Count, rng));

            double bestRead = double.MaxValue, bestExec = double.MaxValue;
            for (int r = 0; r < repeats; r++)
            {
                var sw = Stopwatch.StartNew();
                string text = File.ReadAllText(tempFilePath);
                var tokens = Tokenize(text);
                sw.Stop();

                double exec = Execute(tokens, new CustomStack<string>(), null);
                bestRead = Math.Min(bestRead, sw.Elapsed.TotalMilliseconds);
                bestExec = Math.Min(bestExec, exec);
            }

            results.Add(new StackBenchmarkResult(cfg.Name, cfg.Count, cfg.Comp, bestRead, bestExec));
        }

        try { File.Delete(tempFilePath); } catch { /* не критично */ }
        return results;
    }

    private static string GenBalanced(int count, Random rng)
    {
        var sb = new StringBuilder(count * 6);
        for (int i = 0; i < count; i++)
        {
            int r = rng.Next(100);
            if (r < 50) sb.Append("1,").Append(rng.Next(1, 1000)).Append(' ');
            else if (r < 90) sb.Append("2 ");
            else if (r < 95) sb.Append("3 ");
            else sb.Append("4 ");
        }
        return sb.ToString();
    }

    private static string GenPushOnly(int count, Random rng)
    {
        var sb = new StringBuilder(count * 6);
        for (int i = 0; i < count; i++)
            sb.Append("1,").Append(rng.Next(1, 1000)).Append(' ');
        return sb.ToString();
    }

    private static string GenReadOnly(int count, Random rng)
    {
        var sb = new StringBuilder(count * 2);
        sb.Append("1,x ");
        for (int i = 1; i < count; i++)
            sb.Append(rng.Next(2) == 0 ? "3 " : "4 ");
        return sb.ToString();
    }

    private static string GenPrintHeavy(int count, Random rng)
    {
        var sb = new StringBuilder(count * 6);
        for (int i = 0; i < count; i++)
        {
            if (i % 1000 == 999) sb.Append("5 ");
            else if (rng.Next(100) < 70) sb.Append("1,").Append(rng.Next(1, 500)).Append(' ');
            else sb.Append("2 ");
        }
        return sb.ToString();
    }
}
