using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text;

namespace third.Models;

public class QueueNode<T>
{
    public T Value { get; set; }
    public QueueNode<T>? Next { get; set; }

    public QueueNode(T value) => Value = value;
}

/// <summary>
/// Часть 2: очередь (FIFO) на базе СВОЕГО односвязного списка
/// с указателями на голову (удаление) и хвост (вставка).
/// </summary>
public class CustomQueue<T>
{
    private QueueNode<T>? _head;
    private QueueNode<T>? _tail;
    private int _count;

    public int Count => _count;

    /// <summary>Вставка в хвост, O(1).</summary>
    public void Enqueue(T elem)
    {
        var node = new QueueNode<T>(elem);
        if (_tail == null)
            _head = _tail = node;
        else
        {
            _tail.Next = node;
            _tail = node;
        }
        _count++;
    }

    /// <summary>Удаление из головы, O(1).</summary>
    public T Dequeue()
    {
        if (_head == null)
            throw new InvalidOperationException("Очередь пуста.");

        T val = _head.Value;
        _head = _head.Next;
        if (_head == null) _tail = null;
        _count--;
        return val;
    }

    /// <summary>Первый элемент, O(1).</summary>
    public T Peek()
    {
        if (_head == null)
            throw new InvalidOperationException("Очередь пуста.");
        return _head.Value;
    }

    public bool IsEmpty() => _head == null;

    /// <summary>Печать от начала к концу, O(N).</summary>
    public string Print()
    {
        if (_head == null) return "очередь пуста";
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
        _head = _tail = null;
        _count = 0;
    }

    public List<T> ToList()
    {
        var list = new List<T>(_count);
        for (var cur = _head; cur != null; cur = cur.Next)
            list.Add(cur.Value);
        return list;
    }
}

public record QueueRow(int Index, string Command, string Operation, string CustomResult, string StdResult, bool IsError);

public record QueueBenchmarkResult(string Group, string Name, int Ops, double ReadMs, double CustomMs, double StdMs)
{
    public double DiffMs => Math.Abs(CustomMs - StdMs);
    public double Ratio => Math.Min(CustomMs, StdMs) > 0 ? Math.Max(CustomMs, StdMs) / Math.Min(CustomMs, StdMs) : 1;
    public string Faster => CustomMs <= StdMs ? "своя" : "Queue<T>";
}

public static class QueueCommandProcessor
{
    private static string OperationName(string token) => token switch
    {
        _ when token.StartsWith("1,", StringComparison.Ordinal) => $"вставка({token.Substring(2)})",
        "2" => "удаление",
        "3" => "начало",
        "4" => "пустота?",
        "5" => "печать",
        _ => "?"
    };

    /// <summary>Выполнение команд на СВОЕЙ очереди. results == null — режим замеров.</summary>
    public static double RunCustom(string[] tokens, CustomQueue<string> q, List<(string Text, bool Err)>? results)
    {
        var sw = Stopwatch.StartNew();
        foreach (var token in tokens)
        {
            if (token.StartsWith("1,", StringComparison.Ordinal) && token.Length > 2)
            {
                string elem = token.Substring(2);
                q.Enqueue(elem);
                results?.Add(($"добавлен «{elem}»", false));
                continue;
            }
            switch (token)
            {
                case "2":
                    if (q.IsEmpty()) results?.Add(("очередь пуста", true));
                    else { var v = q.Dequeue(); results?.Add(($"удалён «{v}»", false)); }
                    break;
                case "3":
                    if (q.IsEmpty()) results?.Add(("очередь пуста", true));
                    else { var v = q.Peek(); results?.Add(($"первый «{v}»", false)); }
                    break;
                case "4":
                { bool e = q.IsEmpty(); results?.Add((e ? "true" : "false", false)); break; }
                case "5":
                { var p = q.Print(); results?.Add((p, false)); break; }
                default:
                    results?.Add(("неизвестная команда", true));
                    break;
            }
        }
        sw.Stop();
        return sw.Elapsed.TotalMilliseconds;
    }

    /// <summary>Выполнение тех же команд на стандартной Queue&lt;T&gt;.</summary>
    public static double RunStd(string[] tokens, Queue<string> q, List<(string Text, bool Err)>? results)
    {
        var sw = Stopwatch.StartNew();
        foreach (var token in tokens)
        {
            if (token.StartsWith("1,", StringComparison.Ordinal) && token.Length > 2)
            {
                string elem = token.Substring(2);
                q.Enqueue(elem);
                results?.Add(($"добавлен «{elem}»", false));
                continue;
            }
            switch (token)
            {
                case "2":
                    if (q.Count == 0) results?.Add(("очередь пуста", true));
                    else { var v = q.Dequeue(); results?.Add(($"удалён «{v}»", false)); }
                    break;
                case "3":
                    if (q.Count == 0) results?.Add(("очередь пуста", true));
                    else { var v = q.Peek(); results?.Add(($"первый «{v}»", false)); }
                    break;
                case "4":
                { bool e = q.Count == 0; results?.Add((e ? "true" : "false", false)); break; }
                case "5":
                {
                    string p;
                    if (q.Count == 0) p = "очередь пуста";
                    else
                    {
                        var sb = new StringBuilder();
                        foreach (var item in q)
                        {
                            if (sb.Length > 0) sb.Append(' ');
                            sb.Append(item);
                        }
                        p = sb.ToString();
                    }
                    results?.Add((p, false));
                    break;
                }
                default:
                    results?.Add(("неизвестная команда", true));
                    break;
            }
        }
        sw.Stop();
        return sw.Elapsed.TotalMilliseconds;
    }

    /// <summary>Выполняет команды на обеих реализациях и собирает общий протокол.</summary>
    public static (List<QueueRow> Rows, double CustomMs, double StdMs) ExecuteBoth(
        string[] tokens, CustomQueue<string> cq, Queue<string> sq)
    {
        var rc = new List<(string, bool)>(tokens.Length);
        var rs = new List<(string, bool)>(tokens.Length);
        double cm = RunCustom(tokens, cq, rc);
        double sm = RunStd(tokens, sq, rs);

        var rows = new List<QueueRow>(tokens.Length);
        for (int i = 0; i < tokens.Length; i++)
            rows.Add(new QueueRow(i + 1, tokens[i], OperationName(tokens[i]), rc[i].Item1, rs[i].Item1, rc[i].Item2));
        return (rows, cm, sm);
    }

    public const string GroupLength = "1) Различные по длине";
    public const string GroupComposition = "2) Одинаковые по длине (200 000), разный состав";

    public static List<QueueBenchmarkResult> RunBenchmarks(string tempFilePath, int repeats = 3)
    {
        const int same = 200_000;
        var configs = new (string Group, string Name, int Count, Func<int, Random, string> Gen)[]
        {
            (GroupLength, "1 000 операций", 1_000, GenBalanced),
            (GroupLength, "10 000 операций", 10_000, GenBalanced),
            (GroupLength, "100 000 операций", 100_000, GenBalanced),
            (GroupLength, "1 000 000 операций", 1_000_000, GenBalanced),

            (GroupComposition, "Только просмотр начала и проверка пустоты", same, GenReadOnly),
            (GroupComposition, "Вставка/удаление поочерёдно (длина ≤ 1)", same, GenPingPong),
            (GroupComposition, "Только вставки", same, GenInsertOnly),
            (GroupComposition, "Сначала все вставки, затем все удаления", same, GenFillThenDrain),
            (GroupComposition, "Вставки + печать каждые 2 000 операций", same, GenInsertPrint),
        };

        // Прогрев JIT для обеих реализаций
        var warm = StackCommandProcessor.Tokenize(GenBalanced(5_000, new Random(1)) + GenInsertPrint(5_000, new Random(1)));
        RunCustom(warm, new CustomQueue<string>(), null);
        RunStd(warm, new Queue<string>(), null);

        var rng = new Random(123);
        var results = new List<QueueBenchmarkResult>();
        foreach (var cfg in configs)
        {
            File.WriteAllText(tempFilePath, cfg.Gen(cfg.Count, rng));

            double bestRead = double.MaxValue, bestC = double.MaxValue, bestS = double.MaxValue;
            for (int r = 0; r < repeats; r++)
            {
                var sw = Stopwatch.StartNew();
                var tokens = StackCommandProcessor.Tokenize(File.ReadAllText(tempFilePath));
                sw.Stop();
                bestRead = Math.Min(bestRead, sw.Elapsed.TotalMilliseconds);

                // Чередуем порядок, чтобы ни одна реализация не получала преимущества от «тёплого» GC
                if (r % 2 == 0)
                {
                    bestC = Math.Min(bestC, RunCustom(tokens, new CustomQueue<string>(), null));
                    bestS = Math.Min(bestS, RunStd(tokens, new Queue<string>(), null));
                }
                else
                {
                    bestS = Math.Min(bestS, RunStd(tokens, new Queue<string>(), null));
                    bestC = Math.Min(bestC, RunCustom(tokens, new CustomQueue<string>(), null));
                }
            }
            results.Add(new QueueBenchmarkResult(cfg.Group, cfg.Name, cfg.Count, bestRead, bestC, bestS));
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
            if (r < 50) sb.Append("1,v").Append(i).Append(' ');
            else if (r < 90) sb.Append("2 ");
            else if (r < 95) sb.Append("3 ");
            else sb.Append("4 ");
        }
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

    private static string GenPingPong(int count, Random rng)
    {
        var sb = new StringBuilder(count * 5);
        for (int i = 0; i < count; i++)
            sb.Append(i % 2 == 0 ? $"1,x{i} " : "2 ");
        return sb.ToString();
    }

    private static string GenInsertOnly(int count, Random rng)
    {
        var sb = new StringBuilder(count * 8);
        for (int i = 0; i < count; i++)
            sb.Append("1,v").Append(i).Append(' ');
        return sb.ToString();
    }

    private static string GenFillThenDrain(int count, Random rng)
    {
        var sb = new StringBuilder(count * 6);
        int half = count / 2;
        for (int i = 0; i < half; i++) sb.Append("1,v").Append(i).Append(' ');
        for (int i = half; i < count; i++) sb.Append("2 ");
        return sb.ToString();
    }

    private static string GenInsertPrint(int count, Random rng)
    {
        var sb = new StringBuilder(count * 8);
        for (int i = 0; i < count; i++)
        {
            if (i % 2000 == 1999) sb.Append("5 ");
            else sb.Append("1,v").Append(i).Append(' ');
        }
        return sb.ToString();
    }
}
