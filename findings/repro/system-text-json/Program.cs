// System.Text.Json / Utf8Parser: an exact halfway value written with exactly the
// maximum number of significant digits (112 for float, 767 for double) is rounded
// up (away from even). double.Parse / float.Parse round it correctly to even.
using System;
using System.Buffers.Text;
using System.Globalization;
using System.Text;
using System.Text.Json;

class P {
    static void Main() {
        // 112-digit exact float32 tie (between 0x007cbd62 and 0x007cbd63); correct: 0x007cbd62
        string f = "11455539976387538177088194923862358362703117880826626040520244217645853997133986723611087654717266559600830078125e-150";
        float a = JsonSerializer.Deserialize<float>(f);
        Utf8Parser.TryParse(Encoding.ASCII.GetBytes(f), out float u, out _);
        float b = float.Parse(f, CultureInfo.InvariantCulture);
        Console.WriteLine($"float  JsonSerializer 0x{BitConverter.SingleToUInt32Bits(a):x8}  Utf8Parser 0x{BitConverter.SingleToUInt32Bits(u):x8}  float.Parse 0x{BitConverter.SingleToUInt32Bits(b):x8}  (correct 0x007cbd62)");
        // 767-significant-digit exact binary64 tie; correct: 0x00167a0233375bc2
        string d = System.IO.File.ReadAllLines("cases.txt")[0];
        double c = JsonSerializer.Deserialize<double>(d);
        Utf8Parser.TryParse(Encoding.ASCII.GetBytes(d), out double v, out _);
        double e = double.Parse(d, CultureInfo.InvariantCulture);
        Console.WriteLine($"double JsonSerializer 0x{BitConverter.DoubleToUInt64Bits(c):x16}  Utf8Parser 0x{BitConverter.DoubleToUInt64Bits(v):x16}  double.Parse 0x{BitConverter.DoubleToUInt64Bits(e):x16}  (correct 0x00167a0233375bc2, len {d.Length})");
    }
}
