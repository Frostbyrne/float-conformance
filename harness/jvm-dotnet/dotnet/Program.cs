// float-conformance harness for .NET implementations. argv[0] selects ONE impl:
//   dotnet            : double.Parse / float.Parse (CultureInfo.InvariantCulture, default NumberStyles),
//                       x.ToString(CultureInfo.InvariantCulture) (shortest round-trip since .NET Core 3.0)
//   dotnet-stj        : System.Text.Json JsonSerializer.Deserialize<double[]>("[" + s + "]") /
//                       JsonSerializer.Serialize(new[]{x}), default options
//   dotnet-newtonsoft : Newtonsoft.Json JsonConvert.DeserializeObject<double[]> / SerializeObject, defaults
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

static class H
{
    static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
    static string Hex64(double d) => "0x" + BitConverter.DoubleToInt64Bits(d).ToString("x16");
    static string Hex32(float f) => "0x" + BitConverter.SingleToInt32Bits(f).ToString("x8");
    static string Strip(string t)
    {
        if (t.Length >= 2 && t[0] == '[' && t[^1] == ']') return t.Substring(1, t.Length - 2);
        throw new InvalidOperationException("unexpected serialization: " + t);
    }
    static T One<T>(T[] a)
    {
        if (a == null || a.Length != 1) throw new InvalidOperationException("array length " + (a == null ? "null" : a.Length.ToString()));
        return a[0];
    }
    static string Ver(Type t)
    {
        var a = t.Assembly;
        var info = a.GetCustomAttributes(typeof(System.Reflection.AssemblyInformationalVersionAttribute), false)
            .OfType<System.Reflection.AssemblyInformationalVersionAttribute>().FirstOrDefault();
        return info?.InformationalVersion ?? a.GetName().Version.ToString();
    }
    static string Rt() => System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription;

    static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = Inv;
        CultureInfo.CurrentCulture = Inv;
        string which = args.Length > 0 ? args[0] : "";
        string info, grammar = null;
        Func<string, string> p64, p32; Func<double, string> f64; Func<float, string> f32;
        switch (which)
        {
            case "dotnet":
                info = "System.Double/Single Parse+ToString (" + Rt() + ", System.Private.CoreLib " + Ver(typeof(double)) + ")";
                p64 = s => Hex64(double.Parse(s, Inv));
                p32 = s => Hex32(float.Parse(s, Inv));
                f64 = d => d.ToString(Inv);
                f32 = f => f.ToString(Inv);
                break;
            case "dotnet-stj":
                info = "System.Text.Json " + Ver(typeof(JsonSerializer)) + " (default JsonSerializerOptions) on " + Rt();
                grammar = "json";
                p64 = s => Hex64(One(JsonSerializer.Deserialize<double[]>("[" + s + "]")));
                p32 = s => Hex32(One(JsonSerializer.Deserialize<float[]>("[" + s + "]")));
                f64 = d => Strip(JsonSerializer.Serialize(new[] { d }));
                f32 = f => Strip(JsonSerializer.Serialize(new[] { f }));
                break;
            case "dotnet-newtonsoft":
                info = "Newtonsoft.Json " + Ver(typeof(Newtonsoft.Json.JsonConvert)) + " (JsonConvert defaults) on " + Rt();
                grammar = "json";
                p64 = s => Hex64(One(Newtonsoft.Json.JsonConvert.DeserializeObject<double[]>("[" + s + "]")));
                p32 = s => Hex32(One(Newtonsoft.Json.JsonConvert.DeserializeObject<float[]>("[" + s + "]")));
                f64 = d => Strip(Newtonsoft.Json.JsonConvert.SerializeObject(new[] { d }));
                f32 = f => Strip(Newtonsoft.Json.JsonConvert.SerializeObject(new[] { f }));
                break;
            default:
                Console.Error.WriteLine("usage: harness dotnet|dotnet-stj|dotnet-newtonsoft");
                return 2;
        }
        var ops = new[] { "parse64", "parse32", "print64", "print32" };
        var stdin = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false), false, 1 << 16);
        var stdout = new StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false), 1 << 16);
        var wopt = new JsonSerializerOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.Default };
        string line;
        while ((line = stdin.ReadLine()) != null)
        {
            if (line.Trim().Length == 0) continue;
            string resp;
            try
            {
                var req = JsonNode.Parse(line).AsObject();
                string op = req["op"]?.GetValue<string>();
                if (op == "info")
                {
                    var o = new JsonObject { ["impl"] = info, ["ops"] = new JsonArray(ops.Select(x => (JsonNode)x).ToArray()) };
                    if (grammar != null) o["grammar"] = grammar;
                    resp = o.ToJsonString(wopt);
                }
                else if (!ops.Contains(op))
                {
                    resp = new JsonObject { ["error"] = "unsupported op: " + op }.ToJsonString(wopt);
                }
                else
                {
                    var arr = req[op.StartsWith("parse") ? "s" : "b"].AsArray();
                    var r = new List<string>(arr.Count);
                    foreach (var n in arr)
                    {
                        string x = n.GetValueKind() == JsonValueKind.String ? n.GetValue<string>() : n.ToJsonString();
                        string y;
                        try
                        {
                            switch (op)
                            {
                                case "parse64": y = p64(x); break;
                                case "parse32": y = p32(x); break;
                                case "print64": y = f64(BitConverter.Int64BitsToDouble((long)ulong.Parse(StripX(x), NumberStyles.HexNumber, Inv))); break;
                                default: y = f32(BitConverter.Int32BitsToSingle((int)uint.Parse(StripX(x), NumberStyles.HexNumber, Inv))); break;
                            }
                        }
                        catch (Exception e)
                        {
                            string m = e.GetType().Name + ": " + e.Message;
                            m = m.Replace('\n', ' ').Replace('\r', ' ');
                            if (m.Length > 200) m = m.Substring(0, 200);
                            y = "err:" + m;
                        }
                        r.Add(y);
                    }
                    resp = JsonSerializer.Serialize(new Dictionary<string, List<string>> { ["r"] = r }, wopt);
                }
            }
            catch (Exception e)
            {
                resp = new JsonObject { ["error"] = "err:" + e.GetType().Name + ": " + e.Message }.ToJsonString(wopt);
            }
            stdout.Write(resp); stdout.Write('\n'); stdout.Flush();
        }
        return 0;
    }
    static string StripX(string x) => x.StartsWith("0x") || x.StartsWith("0X") ? x.Substring(2) : x;
}
