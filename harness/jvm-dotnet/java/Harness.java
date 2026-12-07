// float-conformance harness for JVM implementations.
// argv[0] selects ONE impl:
//   java      : Double.parseDouble / Float.parseFloat, Double.toString / Float.toString
//               (whatever JVM runs this class: system OpenJDK 8, Temurin 21, system OpenJDK 26)
//   jackson   : jackson-databind ObjectMapper defaults, readValue("[" + s + "]", double[].class),
//               writeValueAsString(new double[]{x})
//   jackson-fast : same, with StreamReadFeature.USE_FAST_DOUBLE_PARSER and
//               StreamWriteFeature.USE_FAST_DOUBLE_WRITER enabled
//   gson      : new Gson().fromJson("[" + s + "]", double[].class), new Gson().toJson(new double[]{x})
// Compiled with --release 8 so the same class files run on JDK 8.
// Protocol: one JSON object per stdin line -> one JSON line per request on stdout.
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class Harness {
    interface Impl {
        String info();
        String[] ops();
        String grammar(); // null -> omit
        String parse64(String s) throws Throwable;   // returns hex bits
        String parse32(String s) throws Throwable;
        String print64(double d) throws Throwable;
        String print32(float f) throws Throwable;
    }

    static String jvm() {
        return System.getProperty("java.vm.vendor") + " " + System.getProperty("java.runtime.name")
            + " " + System.getProperty("java.runtime.version");
    }

    static String hex64(double d) { return String.format("0x%016x", Double.doubleToRawLongBits(d)); }
    static String hex32(float f) { return String.format("0x%08x", Float.floatToRawIntBits(f)); }

    static String stripArray(String t) {
        if (t.length() >= 2 && t.charAt(0) == '[' && t.charAt(t.length() - 1) == ']')
            return t.substring(1, t.length() - 1);
        throw new IllegalStateException("unexpected serialization: " + t);
    }

    static final String[] ALL = {"parse64", "parse32", "print64", "print32"};

    static class JavaImpl implements Impl {
        public String info() { return "java.lang.Double/Float (" + jvm() + ")"; }
        public String[] ops() { return ALL; }
        public String grammar() { return null; }
        public String parse64(String s) { return hex64(Double.parseDouble(s)); }
        public String parse32(String s) { return hex32(Float.parseFloat(s)); }
        public String print64(double d) { return Double.toString(d); }
        public String print32(float f) { return Float.toString(f); }
    }

    static class JacksonImpl implements Impl {
        final com.fasterxml.jackson.databind.ObjectMapper m;
        final boolean fast;
        JacksonImpl(boolean fast) {
            this.fast = fast;
            if (fast) {
                m = com.fasterxml.jackson.databind.json.JsonMapper.builder()
                    .enable(com.fasterxml.jackson.core.StreamReadFeature.USE_FAST_DOUBLE_PARSER)
                    .enable(com.fasterxml.jackson.core.StreamWriteFeature.USE_FAST_DOUBLE_WRITER)
                    .build();
            } else {
                m = new com.fasterxml.jackson.databind.ObjectMapper();
            }
        }
        public String info() {
            return "jackson-databind " + com.fasterxml.jackson.databind.cfg.PackageVersion.VERSION
                + " / jackson-core " + com.fasterxml.jackson.core.json.PackageVersion.VERSION
                + (fast ? " (USE_FAST_DOUBLE_PARSER+USE_FAST_DOUBLE_WRITER)" : " (defaults)")
                + " on " + jvm();
        }
        public String[] ops() { return ALL; }
        public String grammar() { return "json"; }
        public String parse64(String s) throws Throwable {
            double[] a = m.readValue("[" + s + "]", double[].class);
            if (a == null || a.length != 1) throw new IllegalStateException("array length " + (a == null ? "null" : a.length));
            return hex64(a[0]);
        }
        public String parse32(String s) throws Throwable {
            float[] a = m.readValue("[" + s + "]", float[].class);
            if (a == null || a.length != 1) throw new IllegalStateException("array length " + (a == null ? "null" : a.length));
            return hex32(a[0]);
        }
        public String print64(double d) throws Throwable { return stripArray(m.writeValueAsString(new double[]{d})); }
        public String print32(float f) throws Throwable { return stripArray(m.writeValueAsString(new float[]{f})); }
    }

    static class GsonImpl implements Impl {
        final com.google.gson.Gson g = new com.google.gson.Gson();
        public String info() {
            String v = com.google.gson.Gson.class.getPackage().getImplementationVersion();
            if (v == null) v = GSON_VERSION;
            return "gson " + v + " (new Gson() defaults) on " + jvm();
        }
        public String[] ops() { return ALL; }
        public String grammar() { return "json"; }
        public String parse64(String s) throws Throwable {
            double[] a = g.fromJson("[" + s + "]", double[].class);
            if (a == null || a.length != 1) throw new IllegalStateException("array length " + (a == null ? "null" : a.length));
            return hex64(a[0]);
        }
        public String parse32(String s) throws Throwable {
            float[] a = g.fromJson("[" + s + "]", float[].class);
            if (a == null || a.length != 1) throw new IllegalStateException("array length " + (a == null ? "null" : a.length));
            return hex32(a[0]);
        }
        public String print64(double d) throws Throwable { return stripArray(g.toJson(new double[]{d})); }
        public String print32(float f) throws Throwable { return stripArray(g.toJson(new float[]{f})); }
    }
    static final String GSON_VERSION = "2.15.0"; // pinned in build.sh

    // ---------------- minimal JSON (request side) ----------------
    static final class P {
        final String s; int i = 0;
        P(String s) { this.s = s; }
        void ws() { while (i < s.length() && " \t\r\n".indexOf(s.charAt(i)) >= 0) i++; }
        Object val() {
            ws();
            if (i >= s.length()) throw new IllegalArgumentException("eof");
            char c = s.charAt(i);
            if (c == '{') {
                i++; Map<String, Object> m = new HashMap<>(); ws();
                if (s.charAt(i) == '}') { i++; return m; }
                while (true) {
                    ws(); String k = str(); ws();
                    if (s.charAt(i++) != ':') throw new IllegalArgumentException("expected :");
                    m.put(k, val()); ws();
                    char d = s.charAt(i++);
                    if (d == '}') return m;
                    if (d != ',') throw new IllegalArgumentException("expected , or }");
                }
            }
            if (c == '[') {
                i++; List<Object> l = new ArrayList<>(); ws();
                if (s.charAt(i) == ']') { i++; return l; }
                while (true) {
                    l.add(val()); ws();
                    char d = s.charAt(i++);
                    if (d == ']') return l;
                    if (d != ',') throw new IllegalArgumentException("expected , or ]");
                }
            }
            if (c == '"') return str();
            int st = i;
            while (i < s.length() && ",]} \t\r\n".indexOf(s.charAt(i)) < 0) i++;
            return s.substring(st, i);
        }
        String str() {
            if (s.charAt(i) != '"') throw new IllegalArgumentException("expected string");
            i++; StringBuilder b = new StringBuilder();
            while (true) {
                char c = s.charAt(i++);
                if (c == '"') return b.toString();
                if (c != '\\') { b.append(c); continue; }
                char e = s.charAt(i++);
                switch (e) {
                    case '"': b.append('"'); break;
                    case '\\': b.append('\\'); break;
                    case '/': b.append('/'); break;
                    case 'b': b.append('\b'); break;
                    case 'f': b.append('\f'); break;
                    case 'n': b.append('\n'); break;
                    case 'r': b.append('\r'); break;
                    case 't': b.append('\t'); break;
                    case 'u': b.append((char) Integer.parseInt(s.substring(i, i + 4), 16)); i += 4; break;
                    default: throw new IllegalArgumentException("bad escape");
                }
            }
        }
    }

    static void q(StringBuilder b, String s) {
        b.append('"');
        for (int k = 0; k < s.length(); k++) {
            char c = s.charAt(k);
            if (c == '"') b.append("\\\"");
            else if (c == '\\') b.append("\\\\");
            else if (c < 0x20 || c > 0x7e) b.append(String.format("\\u%04x", (int) c));
            else b.append(c);
        }
        b.append('"');
    }

    static String err(Throwable t) {
        String m = t.getClass().getSimpleName() + (t.getMessage() == null ? "" : ": " + t.getMessage());
        m = m.replace('\n', ' ').replace('\r', ' ');
        if (m.length() > 200) m = m.substring(0, 200);
        return "err:" + m;
    }

    @SuppressWarnings("unchecked")
    static String handle(Impl impl, String line) {
        StringBuilder b = new StringBuilder();
        Map<String, Object> req;
        try {
            req = (Map<String, Object>) new P(line).val();
        } catch (Throwable t) {
            b.append("{\"error\":"); q(b, err(t)); b.append('}'); return b.toString();
        }
        String op = String.valueOf(req.get("op"));
        if (op.equals("info")) {
            b.append("{\"impl\":"); q(b, impl.info()); b.append(",\"ops\":[");
            String[] ops = impl.ops();
            for (int k = 0; k < ops.length; k++) { if (k > 0) b.append(','); q(b, ops[k]); }
            b.append(']');
            if (impl.grammar() != null) { b.append(",\"grammar\":"); q(b, impl.grammar()); }
            b.append('}');
            return b.toString();
        }
        boolean supported = Arrays.asList(impl.ops()).contains(op);
        Object arr = op.startsWith("parse") ? req.get("s") : req.get("b");
        if (!supported || !(arr instanceof List)) {
            b.append("{\"error\":"); q(b, supported ? "missing array" : "unsupported op: " + op); b.append('}');
            return b.toString();
        }
        b.append("{\"r\":[");
        List<Object> l = (List<Object>) arr;
        for (int k = 0; k < l.size(); k++) {
            if (k > 0) b.append(',');
            String x = String.valueOf(l.get(k)), r;
            try {
                switch (op) {
                    case "parse64": r = impl.parse64(x); break;
                    case "parse32": r = impl.parse32(x); break;
                    case "print64": r = impl.print64(Double.longBitsToDouble(Long.parseUnsignedLong(strip0x(x), 16))); break;
                    case "print32": r = impl.print32(Float.intBitsToFloat(Integer.parseUnsignedInt(strip0x(x), 16))); break;
                    default: r = "err:unsupported";
                }
            } catch (Throwable t) {
                r = err(t);
            }
            q(b, r);
        }
        b.append("]}");
        return b.toString();
    }

    static String strip0x(String x) {
        return (x.startsWith("0x") || x.startsWith("0X")) ? x.substring(2) : x;
    }

    public static void main(String[] args) throws Exception {
        String which = args.length > 0 ? args[0] : "";
        Impl impl;
        switch (which) {
            case "java": impl = new JavaImpl(); break;
            case "jackson": impl = new JacksonImpl(false); break;
            case "jackson-fast": impl = new JacksonImpl(true); break;
            case "gson": impl = new GsonImpl(); break;
            default: System.err.println("usage: Harness java|jackson|jackson-fast|gson"); System.exit(2); return;
        }
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8), 1 << 16);
        Writer out = new BufferedWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8), 1 << 16);
        String line;
        while ((line = in.readLine()) != null) {
            if (line.trim().isEmpty()) continue;
            String resp;
            try { resp = handle(impl, line); }
            catch (Throwable t) { StringBuilder b = new StringBuilder("{\"error\":"); q(b, err(t)); resp = b.append('}').toString(); }
            out.write(resp); out.write('\n'); out.flush();
        }
    }
}
