// Newtonsoft.Json 13.0.4: deserializing a JSON number into float rounds twice
// (decimal -> double -> float). float.Parse gives the correctly rounded value.
using System;
using System.Globalization;
using Newtonsoft.Json;

class P {
    static void Main() {
        string[] input = { "1.000000059604644775390625000000001", "7.038531e-26" };
        uint[] want = { 0x3f800001, 0x15ae43fd };
        for (int i = 0; i < input.Length; i++) {
            float n = JsonConvert.DeserializeObject<float>(input[i]);
            float arr = JsonConvert.DeserializeObject<float[]>("[" + input[i] + "]")[0];
            float p = float.Parse(input[i], CultureInfo.InvariantCulture);
            Console.WriteLine($"{input[i],-38} Newtonsoft float 0x{BitConverter.SingleToUInt32Bits(n):x8}  float[] 0x{BitConverter.SingleToUInt32Bits(arr):x8}  float.Parse 0x{BitConverter.SingleToUInt32Bits(p):x8}  correct 0x{want[i]:x8}");
        }
    }
}
