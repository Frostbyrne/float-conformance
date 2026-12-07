// Gson 2.15.0: deserializing a JSON number into float/float[] rounds twice
// (decimal -> double -> float). Float.parseFloat gives the correctly rounded value.
// Run: java -cp gson-2.15.0.jar Repro.java
import com.google.gson.Gson;

public class Repro {
    public static void main(String[] a) {
        String[] in = {"1.000000059604644775390625000000001", "7.038531e-26"};
        int[] want = {0x3f800001, 0x15ae43fd};
        Gson g = new Gson();
        for (int i = 0; i < in.length; i++) {
            float viaGson = g.fromJson(in[i], float.class);
            float viaArr = g.fromJson("[" + in[i] + "]", float[].class)[0];
            float viaJdk = Float.parseFloat(in[i]);
            System.out.printf("%-38s gson float 0x%08x  float[] 0x%08x  Float.parseFloat 0x%08x  correct 0x%08x%n",
                in[i], Float.floatToRawIntBits(viaGson), Float.floatToRawIntBits(viaArr),
                Float.floatToRawIntBits(viaJdk), want[i]);
        }
    }
}
