// float-conformance harness for C/C++ implementations. argv[1] selects impl:
//   glibc-strtod        strtod/strtof                         parse64 parse32
//   libstdcxx-charconv  std::from_chars / std::to_chars       parse64 parse32 print64 print32
//   fast_float          fast_float::from_chars                parse64 parse32
//   double-conversion   StringToDouble/Float + ToShortest     parse64 parse32 print64 print32
//   ryu                 d2s / f2s                             print64 print32
//   ryu-parse           s2d_n / s2f_n                         parse64 parse32
//   dragonbox           jkj::dragonbox::to_chars              print64 print32
//   fmt                 fmt::format("{}")                     print64 print32
// Protocol: one JSON object per stdin line -> one JSON line on stdout (flushed).
#include <cerrno>
#include <charconv>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <gnu/libc-version.h>
#include <iostream>
#include <stdexcept>
#include <string>
#include <system_error>
#include <vector>

#include "fast_float/fast_float.h"
#include "double-conversion/double-conversion.h"
#include "ryu/ryu.h"
#include "ryu/ryu_parse.h"
#include "dragonbox/dragonbox_to_chars.h"
#include "fmt/format.h"

#define STR2(x) #x
#define STR(x) STR2(x)

// ---------------------------------------------------------------- JSON in
struct Req {
  std::string op;
  std::vector<std::string> s, b;
  bool has_s = false, has_b = false;
};

struct P {
  const std::string& t;
  size_t i = 0;
  explicit P(const std::string& x) : t(x) {}
  [[noreturn]] void fail(const char* m) { throw std::runtime_error(std::string(m) + " at " + std::to_string(i)); }
  void ws() { while (i < t.size() && (t[i] == ' ' || t[i] == '\t' || t[i] == '\r' || t[i] == '\n')) ++i; }
  bool eat(char c) { ws(); if (i < t.size() && t[i] == c) { ++i; return true; } return false; }
  void need(char c) { if (!eat(c)) fail("expected char"); }
  static void utf8(std::string& o, uint32_t cp) {
    if (cp < 0x80) o += char(cp);
    else if (cp < 0x800) { o += char(0xC0 | (cp >> 6)); o += char(0x80 | (cp & 63)); }
    else if (cp < 0x10000) { o += char(0xE0 | (cp >> 12)); o += char(0x80 | ((cp >> 6) & 63)); o += char(0x80 | (cp & 63)); }
    else { o += char(0xF0 | (cp >> 18)); o += char(0x80 | ((cp >> 12) & 63)); o += char(0x80 | ((cp >> 6) & 63)); o += char(0x80 | (cp & 63)); }
  }
  uint32_t hex4() {
    if (i + 4 > t.size()) fail("short \\u");
    uint32_t v = 0;
    for (int k = 0; k < 4; ++k) {
      char c = t[i++]; v <<= 4;
      if (c >= '0' && c <= '9') v |= c - '0';
      else if (c >= 'a' && c <= 'f') v |= c - 'a' + 10;
      else if (c >= 'A' && c <= 'F') v |= c - 'A' + 10;
      else fail("bad \\u");
    }
    return v;
  }
  std::string str() {
    ws(); if (i >= t.size() || t[i] != '"') fail("expected string"); ++i;
    std::string o;
    for (;;) {
      if (i >= t.size()) fail("unterminated string");
      char c = t[i++];
      if (c == '"') return o;
      if (c != '\\') { o += c; continue; }
      if (i >= t.size()) fail("bad escape");
      char e = t[i++];
      switch (e) {
        case '"': o += '"'; break; case '\\': o += '\\'; break; case '/': o += '/'; break;
        case 'b': o += '\b'; break; case 'f': o += '\f'; break; case 'n': o += '\n'; break;
        case 'r': o += '\r'; break; case 't': o += '\t'; break;
        case 'u': {
          uint32_t cp = hex4();
          if (cp >= 0xD800 && cp < 0xDC00 && i + 6 <= t.size() && t[i] == '\\' && t[i + 1] == 'u') {
            size_t save = i; i += 2; uint32_t lo = hex4();
            if (lo >= 0xDC00 && lo < 0xE000) cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00);
            else i = save;
          }
          utf8(o, cp); break;
        }
        default: fail("bad escape");
      }
    }
  }
  void skip() {  // skip any JSON value
    ws(); if (i >= t.size()) fail("eof");
    char c = t[i];
    if (c == '"') { str(); return; }
    if (c == '[') { ++i; if (eat(']')) return; do skip(); while (eat(',')); need(']'); return; }
    if (c == '{') { ++i; if (eat('}')) return; do { str(); need(':'); skip(); } while (eat(',')); need('}'); return; }
    while (i < t.size() && t[i] != ',' && t[i] != ']' && t[i] != '}' && t[i] != ' ') ++i;
  }
  std::vector<std::string> strarr() {
    std::vector<std::string> v; need('[');
    if (eat(']')) return v;
    do v.push_back(str()); while (eat(','));
    need(']'); return v;
  }
  Req req() {
    Req r; need('{');
    if (!eat('}')) {
      do {
        std::string k = str(); need(':');
        if (k == "op") r.op = str();
        else if (k == "s") { r.s = strarr(); r.has_s = true; }
        else if (k == "b") { r.b = strarr(); r.has_b = true; }
        else skip();
      } while (eat(','));
      need('}');
    }
    return r;
  }
};

// ---------------------------------------------------------------- JSON out
static void jstr(std::string& o, const std::string& s) {
  o += '"';
  for (unsigned char c : s) {
    switch (c) {
      case '"': o += "\\\""; break; case '\\': o += "\\\\"; break;
      case '\n': o += "\\n"; break; case '\r': o += "\\r"; break; case '\t': o += "\\t"; break;
      default:
        if (c < 0x20) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); o += b; }
        else o += char(c);
    }
  }
  o += '"';
}

// ---------------------------------------------------------------- bits helpers
static std::string hex64(double d) { uint64_t u; memcpy(&u, &d, 8); char b[24]; snprintf(b, sizeof b, "0x%016llx", (unsigned long long)u); return b; }
static std::string hex32(float f) { uint32_t u; memcpy(&u, &f, 4); char b[16]; snprintf(b, sizeof b, "0x%08x", u); return b; }
static bool unhex(const std::string& h, int ndig, uint64_t& out) {
  if (h.size() != size_t(ndig) + 2 || h[0] != '0' || (h[1] != 'x' && h[1] != 'X')) return false;
  auto r = std::from_chars(h.data() + 2, h.data() + h.size(), out, 16);
  return r.ec == std::errc() && r.ptr == h.data() + h.size();
}
static bool get64(const std::string& h, double& d) { uint64_t u; if (!unhex(h, 16, u)) return false; memcpy(&d, &u, 8); return true; }
static bool get32(const std::string& h, float& f) { uint64_t u; if (!unhex(h, 8, u)) return false; uint32_t v = uint32_t(u); memcpy(&f, &v, 4); return true; }
static std::string errc_name(std::errc e) {
  if (e == std::errc::invalid_argument) return "err:invalid_argument";
  if (e == std::errc::result_out_of_range) return "err:result_out_of_range";
  return "err:errc" + std::to_string(int(e));
}

// ---------------------------------------------------------------- implementations
struct Impl {
  virtual ~Impl() = default;
  virtual std::string name() = 0;
  virtual std::vector<std::string> ops() = 0;
  virtual std::string parse64(const std::string&) { throw std::runtime_error("unsupported"); }
  virtual std::string parse32(const std::string&) { throw std::runtime_error("unsupported"); }
  virtual std::string print64(double) { throw std::runtime_error("unsupported"); }
  virtual std::string print32(float) { throw std::runtime_error("unsupported"); }
};

struct Glibc : Impl {
  std::string name() override { return std::string("glibc ") + gnu_get_libc_version() + " strtod/strtof (C locale)"; }
  std::vector<std::string> ops() override { return {"parse64", "parse32"}; }
  template <class T, class F> std::string go(const std::string& s, F f, std::string (*hx)(T)) {
    const char* b = s.c_str(); char* e = nullptr; errno = 0;
    T v = f(b, &e);
    if (s.empty() || e == b) return "err:no conversion";
    if (size_t(e - b) != s.size()) return "err:trailing junk at " + std::to_string(e - b);
    return hx(v);  // ERANGE (overflow/underflow) still yields the returned value
  }
  std::string parse64(const std::string& s) override { return go<double>(s, [](const char* b, char** e) { return strtod(b, e); }, hex64); }
  std::string parse32(const std::string& s) override { return go<float>(s, [](const char* b, char** e) { return strtof(b, e); }, hex32); }
};

struct Libstdcxx : Impl {
  std::string name() override { return std::string("libstdc++ ") + STR(_GLIBCXX_RELEASE) + " (" + __VERSION__ + ", __GLIBCXX__=" + STR(__GLIBCXX__) + ") std::from_chars/std::to_chars"; }
  std::vector<std::string> ops() override { return {"parse64", "parse32", "print64", "print32"}; }
  template <class T> std::string fc(const std::string& s, std::string (*hx)(T)) {
    T v{}; auto r = std::from_chars(s.data(), s.data() + s.size(), v);
    if (r.ec != std::errc()) return errc_name(r.ec);  // value unmodified on error per [charconv.from.chars]
    if (r.ptr != s.data() + s.size()) return "err:trailing junk at " + std::to_string(r.ptr - s.data());
    return hx(v);
  }
  template <class T> std::string tc(T x) {
    char b[64]; auto r = std::to_chars(b, b + sizeof b, x);
    if (r.ec != std::errc()) return errc_name(r.ec);
    return std::string(b, r.ptr);
  }
  std::string parse64(const std::string& s) override { return fc<double>(s, hex64); }
  std::string parse32(const std::string& s) override { return fc<float>(s, hex32); }
  std::string print64(double x) override { return tc(x); }
  std::string print32(float x) override { return tc(x); }
};

struct FastFloat : Impl {
  std::string name() override { return std::string("fast_float ") + FF_VER + " fast_float::from_chars"; }
  std::vector<std::string> ops() override { return {"parse64", "parse32"}; }
  template <class T> std::string go(const std::string& s, std::string (*hx)(T)) {
    T v{}; auto r = fast_float::from_chars(s.data(), s.data() + s.size(), v);
    if (r.ec == std::errc::invalid_argument) return errc_name(r.ec);
    if (r.ptr != s.data() + s.size()) return "err:trailing junk at " + std::to_string(r.ptr - s.data());
    // fast_float stores the rounded value (inf / 0) even when ec == result_out_of_range.
    return hx(v);
  }
  std::string parse64(const std::string& s) override { return go<double>(s, hex64); }
  std::string parse32(const std::string& s) override { return go<float>(s, hex32); }
};

struct DoubleConv : Impl {
  using SC = double_conversion::StringToDoubleConverter;
  using DC = double_conversion::DoubleToStringConverter;
  SC sc{SC::NO_FLAGS, 0.0, 0.0, "Infinity", "NaN"};
  std::string name() override { return std::string("double-conversion ") + DC_VER + " StringToDoubleConverter(NO_FLAGS)/EcmaScriptConverter().ToShortest"; }
  std::vector<std::string> ops() override { return {"parse64", "parse32", "print64", "print32"}; }
  std::string parse64(const std::string& s) override {
    if (s.size() > 0x7fffffff) return "err:too long";
    int n = 0; double v = sc.StringToDouble(s.data(), int(s.size()), &n);
    if (s.empty()) return "err:empty";
    if (size_t(n) != s.size()) return "err:junk (processed " + std::to_string(n) + ")";
    return hex64(v);
  }
  std::string parse32(const std::string& s) override {
    if (s.size() > 0x7fffffff) return "err:too long";
    int n = 0; float v = sc.StringToFloat(s.data(), int(s.size()), &n);
    if (s.empty()) return "err:empty";
    if (size_t(n) != s.size()) return "err:junk (processed " + std::to_string(n) + ")";
    return hex32(v);
  }
  std::string print64(double x) override {
    char b[128]; double_conversion::StringBuilder sb(b, sizeof b);
    if (!DC::EcmaScriptConverter().ToShortest(x, &sb)) return "err:ToShortest failed";
    return sb.Finalize();
  }
  std::string print32(float x) override {
    char b[128]; double_conversion::StringBuilder sb(b, sizeof b);
    if (!DC::EcmaScriptConverter().ToShortestSingle(x, &sb)) return "err:ToShortestSingle failed";
    return sb.Finalize();
  }
};

struct Ryu : Impl {
  std::string name() override { return std::string("ryu ") + RYU_VER + " d2s/f2s"; }
  std::vector<std::string> ops() override { return {"print64", "print32"}; }
  std::string print64(double x) override { char b[32]; int n = d2s_buffered_n(x, b); return std::string(b, n); }
  std::string print32(float x) override { char b[32]; int n = f2s_buffered_n(x, b); return std::string(b, n); }
};

struct RyuParse : Impl {
  std::string name() override { return std::string("ryu ") + RYU_VER + " s2d_n/s2f_n (experimental parser)"; }
  std::vector<std::string> ops() override { return {"parse64", "parse32"}; }
  static std::string st(Status s) {
    switch (s) { case INPUT_TOO_SHORT: return "err:INPUT_TOO_SHORT"; case INPUT_TOO_LONG: return "err:INPUT_TOO_LONG";
                 case MALFORMED_INPUT: return "err:MALFORMED_INPUT"; default: return "err:status" + std::to_string(int(s)); }
  }
  std::string parse64(const std::string& s) override {
    if (s.size() > 0x7fffffff) return "err:too long";
    double v = 0; Status r = s2d_n(s.data(), int(s.size()), &v);
    return r == SUCCESS ? hex64(v) : st(r);
  }
  std::string parse32(const std::string& s) override {
    if (s.size() > 0x7fffffff) return "err:too long";
    float v = 0; Status r = s2f_n(s.data(), int(s.size()), &v);
    return r == SUCCESS ? hex32(v) : st(r);
  }
};

struct Dragonbox : Impl {
  std::string name() override { return std::string("dragonbox ") + DB_VER + " jkj::dragonbox::to_chars"; }
  std::vector<std::string> ops() override { return {"print64", "print32"}; }
  std::string print64(double x) override { char b[jkj::dragonbox::max_output_string_length<jkj::dragonbox::ieee754_binary64> + 1]; return jkj::dragonbox::to_chars(x, b), std::string(b); }
  std::string print32(float x) override { char b[jkj::dragonbox::max_output_string_length<jkj::dragonbox::ieee754_binary32> + 1]; return jkj::dragonbox::to_chars(x, b), std::string(b); }
};

struct Fmt : Impl {
  std::string name() override { return std::string("{fmt} ") + FMT_VER + " (FMT_VERSION=" + std::to_string(FMT_VERSION) + ") fmt::format(\"{}\")"; }
  std::vector<std::string> ops() override { return {"print64", "print32"}; }
  std::string print64(double x) override { return fmt::format("{}", x); }
  std::string print32(float x) override { return fmt::format("{}", x); }
};

static Impl* make(const std::string& n) {
  if (n == "glibc-strtod") return new Glibc;
  if (n == "libstdcxx-charconv") return new Libstdcxx;
  if (n == "fast_float") return new FastFloat;
  if (n == "double-conversion") return new DoubleConv;
  if (n == "ryu") return new Ryu;
  if (n == "ryu-parse") return new RyuParse;
  if (n == "dragonbox") return new Dragonbox;
  if (n == "fmt") return new Fmt;
  return nullptr;
}

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: %s IMPL\n", argv[0]); return 2; }
  Impl* im = make(argv[1]);
  if (!im) { fprintf(stderr, "unknown impl %s\n", argv[1]); return 2; }
  std::ios::sync_with_stdio(false);
  std::string line;
  while (std::getline(std::cin, line)) {
    std::string o;
    try {
      P p(line); Req r = p.req();
      auto ops = im->ops();
      bool sup = false; for (auto& x : ops) sup |= (x == r.op);
      if (r.op == "info") {
        o = "{\"impl\":"; jstr(o, im->name()); o += ",\"ops\":[";
        for (size_t k = 0; k < ops.size(); ++k) { if (k) o += ','; jstr(o, ops[k]); }
        o += "],\"grammar\":\"general\"}";
      } else if (!sup) {
        o = "{\"error\":"; jstr(o, "unsupported op " + r.op); o += "}";
      } else {
        bool parse = r.op.compare(0, 5, "parse") == 0;
        bool is64 = r.op.back() == '4';
        const auto& in = parse ? r.s : r.b;
        if (parse ? !r.has_s : !r.has_b) throw std::runtime_error(parse ? "missing s" : "missing b");
        o = "{\"r\":[";
        for (size_t k = 0; k < in.size(); ++k) {
          std::string res;
          try {
            if (parse) res = is64 ? im->parse64(in[k]) : im->parse32(in[k]);
            else if (is64) { double d; res = get64(in[k], d) ? im->print64(d) : "err:bad bits"; }
            else { float f; res = get32(in[k], f) ? im->print32(f) : "err:bad bits"; }
          } catch (const std::exception& e) {
            res = std::string("err:exception ") + e.what();
          } catch (...) { res = "err:exception"; }
          if (k) o += ',';
          jstr(o, res);
        }
        o += "]}";
      }
    } catch (const std::exception& e) {
      o = "{\"error\":"; jstr(o, e.what()); o += "}";
    }
    fwrite(o.data(), 1, o.size(), stdout); fputc('\n', stdout); fflush(stdout);
  }
  return 0;
}
