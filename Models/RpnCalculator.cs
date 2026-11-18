using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Text;

namespace third.Models;

/// <summary>Шаг вычисления постфиксной записи (состояние стека после токена).</summary>
public class RpnStep
{
    public int StepNumber { get; set; }
    public string Token { get; set; } = "";
    public string ActionDescription { get; set; } = "";
    public List<string> StackSnapshotBottomUp { get; set; } = new();
}

public class RpnEvaluationResult
{
    public double Result { get; set; }
    public List<RpnStep> Steps { get; set; } = new();
    public int TokenCount { get; set; }
    public int NumberCount { get; set; }
    public int BinaryCount { get; set; }
    public int UnaryCount { get; set; }
    public int PushCount { get; set; }
    public int PopCount { get; set; }
    public int MaxStackDepth { get; set; }
}

/// <summary>Шаг алгоритма сортировочной станции (инфикс → постфикс).</summary>
public record ShuntStep(int Index, string Token, string Action, string OpStack, string Output);

/// <summary>Точка эмпирической оценки сложности.</summary>
public record ComplexityPoint(int N, double EvalMs, double NsPerToken, double ConvertMs);

/// <summary>
/// Часть 1: перевод инфиксной записи в постфиксную и вычисление постфиксной записи
/// с использованием СВОЕГО стека CustomStack&lt;T&gt;.
/// Операции: +, -, *, :, /, ^, ln, cos, sin, sqrt, скобки.
/// </summary>
public static class RpnCalculator
{
    private static readonly char[] Separators = { ' ', '\t', '\r', '\n' };

    public static bool IsFunction(string t) => t is "ln" or "cos" or "sin" or "sqrt";

    public static bool IsBinaryOperator(string t) => t is "+" or "-" or "*" or ":" or "/" or "^";

    private static int Precedence(string op) => op switch
    {
        "+" or "-" => 1,
        "*" or ":" or "/" => 2,
        "^" => 3,
        _ => 0
    };

    private static bool IsNumber(string t) =>
        double.TryParse(t.Replace(',', '.'), NumberStyles.Float, CultureInfo.InvariantCulture, out _);

    // ------------------------------------------------------------------
    // Разбор инфиксной строки на токены
    // ------------------------------------------------------------------
    public static List<string> TokenizeInfix(string infix)
    {
        var tokens = new List<string>();
        int i = 0;
        while (i < infix.Length)
        {
            char c = infix[i];
            if (char.IsWhiteSpace(c)) { i++; continue; }

            bool unaryContext = tokens.Count == 0 || tokens[^1] == "(" || IsBinaryOperator(tokens[^1]);

            if (c == '-' && unaryContext)
            {
                // Унарный минус в начале выражения или после «(» → «0 - …»,
                // после бинарного оператора перед числом → отрицательное число.
                bool afterOperator = tokens.Count > 0 && IsBinaryOperator(tokens[^1]);
                if (afterOperator && i + 1 < infix.Length && char.IsDigit(infix[i + 1]))
                {
                    i++;
                    tokens.Add("-" + ReadNumber(infix, ref i));
                    continue;
                }
                if (afterOperator)
                    throw new ArgumentException($"Унарный минус после оператора поддерживается только перед числом (позиция {i + 1}). Используйте скобки: 2*(0-x).");
                tokens.Add("0");
                tokens.Add("-");
                i++;
                continue;
            }

            if (char.IsDigit(c) || c == '.')
            {
                tokens.Add(ReadNumber(infix, ref i));
                continue;
            }

            if (char.IsLetter(c))
            {
                var sb = new StringBuilder();
                while (i < infix.Length && char.IsLetter(infix[i]))
                    sb.Append(char.ToLowerInvariant(infix[i++]));
                string name = sb.ToString();
                if (!IsFunction(name))
                    throw new ArgumentException($"Неизвестная функция «{name}». Доступны: ln, cos, sin, sqrt.");
                tokens.Add(name);
                continue;
            }

            if ("+-*:/^()".IndexOf(c) >= 0)
            {
                tokens.Add(c.ToString());
                i++;
                continue;
            }

            throw new ArgumentException($"Недопустимый символ «{c}» в позиции {i + 1}.");
        }
        return tokens;
    }

    private static string ReadNumber(string s, ref int i)
    {
        var sb = new StringBuilder();
        while (i < s.Length && (char.IsDigit(s[i]) || s[i] == '.' || s[i] == ','))
        {
            sb.Append(s[i] == ',' ? '.' : s[i]);
            i++;
        }
        return sb.ToString();
    }

    // ------------------------------------------------------------------
    // Инфикс → постфикс (алгоритм сортировочной станции Дейкстры)
    // ------------------------------------------------------------------
    public static string InfixToPostfix(string infix) => InfixToPostfix(infix, null);

    public static string InfixToPostfix(string infix, List<ShuntStep>? trace)
    {
        var tokens = TokenizeInfix(infix);
        if (tokens.Count == 0) throw new ArgumentException("Выражение пустое.");

        var output = new List<string>();
        var ops = new CustomStack<string>();
        int n = 0;

        void Log(string token, string action)
        {
            if (trace == null) return;
            trace.Add(new ShuntStep(++n, token, action,
                string.Join(" ", ops.ToBottomUpList()),
                string.Join(" ", output)));
        }

        foreach (var token in tokens)
        {
            if (IsNumber(token))
            {
                output.Add(token);
                Log(token, "число → в выход");
            }
            else if (IsFunction(token) || token == "(")
            {
                ops.Push(token);
                Log(token, $"Push({token}) в стек операций");
            }
            else if (token == ")")
            {
                var moved = new List<string>();
                while (!ops.IsEmpty() && ops.Top() != "(")
                {
                    moved.Add(ops.Top());
                    output.Add(ops.Pop());
                }
                if (ops.IsEmpty())
                    throw new ArgumentException("Несогласованные скобки: лишняя «)».");
                ops.Pop();
                if (!ops.IsEmpty() && IsFunction(ops.Top()))
                {
                    moved.Add(ops.Top());
                    output.Add(ops.Pop());
                }
                Log(token, moved.Count == 0
                    ? "снять «(»"
                    : $"выталкиваем {string.Join(" ", moved)} до «(»");
            }
            else if (IsBinaryOperator(token))
            {
                var moved = new List<string>();
                while (!ops.IsEmpty() && ops.Top() != "(")
                {
                    string top = ops.Top();
                    bool popIt = IsFunction(top)
                                 || Precedence(top) > Precedence(token)
                                 || (Precedence(top) == Precedence(token) && token != "^");
                    if (!popIt) break;
                    moved.Add(top);
                    output.Add(ops.Pop());
                }
                ops.Push(token);
                Log(token, moved.Count == 0
                    ? $"Push({token})"
                    : $"выталкиваем {string.Join(" ", moved)}, Push({token})");
            }
            else
            {
                throw new ArgumentException($"Неизвестный токен «{token}».");
            }
        }

        var rest = new List<string>();
        while (!ops.IsEmpty())
        {
            string top = ops.Pop();
            if (top == "(")
                throw new ArgumentException("Несогласованные скобки: не хватает «)».");
            rest.Add(top);
            output.Add(top);
        }
        if (rest.Count > 0) Log("конец", $"выталкиваем остаток: {string.Join(" ", rest)}");

        return string.Join(" ", output);
    }

    // ------------------------------------------------------------------
    // Вычисление постфиксной записи
    // ------------------------------------------------------------------
    private static double ApplyBinary(string op, double a, double b) => op switch
    {
        "+" => a + b,
        "-" => a - b,
        "*" => a * b,
        ":" or "/" => b == 0 ? throw new DivideByZeroException("Деление на ноль.") : a / b,
        "^" => Math.Pow(a, b),
        _ => throw new InvalidOperationException($"Неизвестная операция {op}")
    };

    private static double ApplyUnary(string f, double a) => f switch
    {
        "ln" => a <= 0 ? throw new ArgumentException("Аргумент ln должен быть > 0.") : Math.Log(a),
        "cos" => Math.Cos(a),
        "sin" => Math.Sin(a),
        "sqrt" => a < 0 ? throw new ArgumentException("Аргумент sqrt должен быть ≥ 0.") : Math.Sqrt(a),
        _ => throw new InvalidOperationException($"Неизвестная функция {f}")
    };

    public static RpnEvaluationResult EvaluatePostfix(string postfix)
    {
        var tokens = postfix.Split(Separators, StringSplitOptions.RemoveEmptyEntries);
        var stack = new CustomStack<double>();
        var res = new RpnEvaluationResult();
        int step = 1;

        foreach (var raw in tokens)
        {
            string token = raw.ToLowerInvariant();
            // Скобки в постфиксной записи не нужны — пропускаем, если встретились в файле
            if (token is "(" or ")") continue;
            res.TokenCount++;

            if (double.TryParse(token.Replace(',', '.'), NumberStyles.Float, CultureInfo.InvariantCulture, out double num))
            {
                stack.Push(num);
                res.NumberCount++;
                res.PushCount++;
                res.MaxStackDepth = Math.Max(res.MaxStackDepth, stack.Count);
                res.Steps.Add(new RpnStep
                {
                    StepNumber = step++, Token = raw,
                    ActionDescription = $"Push({Fmt(num)})",
                    StackSnapshotBottomUp = Snapshot(stack)
                });
            }
            else if (IsBinaryOperator(token))
            {
                if (stack.Count < 2)
                    throw new InvalidOperationException($"Для операции «{token}» в стеке недостаточно операндов (шаг {step}).");
                double b = stack.Pop();
                double a = stack.Pop();
                double r = ApplyBinary(token, a, b);
                stack.Push(r);
                res.BinaryCount++;
                res.PopCount += 2;
                res.PushCount++;
                res.Steps.Add(new RpnStep
                {
                    StepNumber = step++, Token = raw,
                    ActionDescription = $"Pop {Fmt(b)}, Pop {Fmt(a)}; {Fmt(a)} {token} {Fmt(b)} = {Fmt(r)}; Push({Fmt(r)})",
                    StackSnapshotBottomUp = Snapshot(stack)
                });
            }
            else if (IsFunction(token))
            {
                if (stack.IsEmpty())
                    throw new InvalidOperationException($"Для функции «{token}» в стеке нет операнда (шаг {step}).");
                double a = stack.Pop();
                double r = ApplyUnary(token, a);
                stack.Push(r);
                res.UnaryCount++;
                res.PopCount++;
                res.PushCount++;
                res.Steps.Add(new RpnStep
                {
                    StepNumber = step++, Token = raw,
                    ActionDescription = $"Pop {Fmt(a)}; {token}({Fmt(a)}) = {Fmt(r)}; Push({Fmt(r)})",
                    StackSnapshotBottomUp = Snapshot(stack)
                });
            }
            else
            {
                throw new ArgumentException($"Неизвестный токен «{raw}» в постфиксной записи.");
            }
        }

        if (stack.IsEmpty())
            throw new InvalidOperationException("Выражение пустое.");
        if (stack.Count > 1)
            throw new InvalidOperationException($"После вычисления в стеке осталось {stack.Count} значения — не хватает операций.");

        res.Result = stack.Pop();
        res.PopCount++;
        return res;
    }

    /// <summary>Вычисление без трассировки — для замеров времени.</summary>
    public static double EvaluateFast(string[] tokens)
    {
        var stack = new CustomStack<double>();
        foreach (var t in tokens)
        {
            if (IsBinaryOperator(t))
            {
                double b = stack.Pop();
                double a = stack.Pop();
                stack.Push(ApplyBinary(t, a, b));
            }
            else if (IsFunction(t))
            {
                stack.Push(ApplyUnary(t, stack.Pop()));
            }
            else
            {
                stack.Push(double.Parse(t, CultureInfo.InvariantCulture));
            }
        }
        return stack.Pop();
    }

    /// <summary>
    /// Эмпирическая проверка оценки T(N) = O(N): вычисляем выражения из N токенов
    /// и смотрим, что время на один токен остаётся примерно постоянным.
    /// </summary>
    public static List<ComplexityPoint> MeasureComplexity()
    {
        int[] sizes = { 1_000, 10_000, 100_000, 1_000_000 };
        var points = new List<ComplexityPoint>();

        // прогрев
        EvaluateFast(GeneratePostfix(10_001).Split(' '));
        InfixToPostfix(GenerateInfix(2_000));

        foreach (int n in sizes)
        {
            var tokens = GeneratePostfix(n).Split(' ');
            double best = double.MaxValue;
            for (int r = 0; r < 3; r++)
            {
                var sw = Stopwatch.StartNew();
                EvaluateFast(tokens);
                sw.Stop();
                best = Math.Min(best, sw.Elapsed.TotalMilliseconds);
            }

            string infix = GenerateInfix(n / 2);
            var sw2 = Stopwatch.StartNew();
            InfixToPostfix(infix);
            sw2.Stop();

            points.Add(new ComplexityPoint(tokens.Length, best, best * 1_000_000 / tokens.Length, sw2.Elapsed.TotalMilliseconds));
        }
        return points;
    }

    /// <summary>Постфиксная запись примерно из n токенов: 1 2 * 2 : 1 + 1 - …</summary>
    private static string GeneratePostfix(int n)
    {
        string[] cycle = { "2", "*", "2", ":", "1", "+", "1", "-" };
        var sb = new StringBuilder(n * 2);
        sb.Append('1');
        for (int i = 1; i < n; i++)
            sb.Append(' ').Append(cycle[(i - 1) % cycle.Length]);
        // выражение должно заканчиваться операцией
        int len = (n - 1) % 2;
        if (len == 1) sb.Append(" +");
        return sb.ToString();
    }

    private static string GenerateInfix(int numbers)
    {
        var sb = new StringBuilder(numbers * 4);
        sb.Append('1');
        string[] ops = { "+", "*", "-", ":" };
        for (int i = 1; i < numbers; i++)
            sb.Append(' ').Append(ops[i % 4]).Append(' ').Append(i % 9 + 1);
        return sb.ToString();
    }

    private static List<string> Snapshot(CustomStack<double> stack)
    {
        var list = stack.ToBottomUpList();
        var res = new List<string>(list.Count);
        foreach (var d in list) res.Add(Fmt(d));
        return res;
    }

    public static string Fmt(double d)
    {
        if (double.IsNaN(d) || double.IsInfinity(d)) return d.ToString(CultureInfo.InvariantCulture);
        return Math.Round(d, 6).ToString("0.######", CultureInfo.InvariantCulture);
    }
}
