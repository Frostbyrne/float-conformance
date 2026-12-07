// float-conformance harness for C/C++ JSON libraries.
// Usage: cjson-harness <impl>   (impl names: see kImpls below / impls.json)
// Protocol: JSON lines on stdin, one JSON line out per request (flushed).
// The request reader below is a tiny self-contained JSON reader (strings and arrays
// of strings only) so that the protocol layer does not depend on any library under test
// and so lone surrogates / odd bytes in corpus strings never kill a batch.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <cmath>
#include <string>
#include <vector>
#include <functional>
#include <pthread.h>

#include "rapidjson/document.h"
#include "rapidjson/writer.h"
#include "rapidjson/stringbuffer.h"
#include "rapidjson/error/en.h"
#include "nlohmann/json.hpp"
#include "simdjson.h"
#include "yyjson.h"
#include "cJSON.h"
#include "jansson.h"
extern "C" {
const char *jc_version_c(void);
int jc_parse_c(const char *buf, size_t len, double *out, char *err, size_t errlen);
int jc_print_c(double x, char *out, size_t outlen);
}
#include "sajson.h"

#ifndef PIN_RAPIDJSON
#define PIN_RAPIDJSON "?"
#endif
#ifndef PIN_SAJSON
#define PIN_SAJSON "?"
#endif

using std::string;

// ---------------------------------------------------------------- helpers
static string hex64(double d) {
  uint64_t u; memcpy(&u, &d, 8);
  char b[24]; snprintf(b, sizeof b, "0x%016llx", (unsigned long long)u);
  return b;
}
static bool unhex64(const string &s, double &out) {
  const char *p = s.c_str();
  if (s.size() < 3 || p[0] != '0' || (p[1] != 'x' && p[1] != 'X')) return false;
  char *end; errno = 0;
  unsigned long long u = strtoull(p + 2, &end, 16);
  if (*end || errno || end == p + 2) return false;
  uint64_t v = u; memcpy(&out, &v, 8); return true;
}
// Extract the single number text from a serialized one-element array "[x]".
static string strip_array(const string &t) {
  size_t a = t.find('['), b = t.rfind(']');
  if (a == string::npos || b == string::npos || b <= a) return "err:unexpected serialization: " + t;
  string in = t.substr(a + 1, b - a - 1);
  size_t i = in.find_first_not_of(" \t\r\n"), j = in.find_last_not_of(" \t\r\n");
  if (i == string::npos) return "err:empty serialization: " + t;
  return in.substr(i, j - i + 1);
}

// ---------------------------------------------------------------- implementations
struct Impl {
  const char *name;
  std::function<string()> version;
  std::function<string(const string &)> parse64;   // returns hex or err:
  std::function<string(double)> print64;           // returns text or err:
};

// RapidJSON
template <unsigned Flags> static string rj_parse(const string &s) {
  string doc = "[" + s + "]";
  rapidjson::Document d;
  d.Parse<Flags>(doc.data(), doc.size());
  if (d.HasParseError())
    return string("err:") + rapidjson::GetParseError_En(d.GetParseError()) + " at " + std::to_string(d.GetErrorOffset());
  if (!d.IsArray() || d.Size() != 1) return "err:not a one-element array";
  if (!d[0].IsNumber()) return "err:element is not a number";
  return hex64(d[0].GetDouble());
}
static string rj_print(double x) {
  rapidjson::Document d(rapidjson::kArrayType);
  d.PushBack(rapidjson::Value(x), d.GetAllocator());
  rapidjson::StringBuffer sb;
  rapidjson::Writer<rapidjson::StringBuffer> w(sb);
  if (!d.Accept(w)) return "err:Writer refused value";
  return strip_array(string(sb.GetString(), sb.GetSize()));
}

// nlohmann/json
static string nl_parse(const string &s) {
  try {
    nlohmann::json j = nlohmann::json::parse("[" + s + "]");
    if (!j.is_array() || j.size() != 1) return "err:not a one-element array";
    if (!j[0].is_number()) return "err:element is not a number";
    return hex64(j[0].get<double>());
  } catch (std::exception &e) { return string("err:") + e.what(); }
}
static string nl_print(double x) {
  try { return strip_array(nlohmann::json::array({x}).dump()); }
  catch (std::exception &e) { return string("err:") + e.what(); }
}

// simdjson (DOM API)
static simdjson::dom::parser &sj_parser() { static simdjson::dom::parser p; return p; }
static string sj_parse(const string &s) {
  simdjson::padded_string ps("[" + s + "]");
  simdjson::dom::element root;
  auto err = sj_parser().parse(ps).get(root);
  if (err) return string("err:") + simdjson::error_message(err);
  simdjson::dom::array arr;
  if (root.get_array().get(arr)) return "err:not an array";
  if (arr.size() != 1) return "err:not a one-element array";
  simdjson::dom::element e = arr.at(0).value_unsafe();
  if (!e.is_number()) return "err:element is not a number";
  double d;
  err = e.get_double().get(d);
  if (err) return string("err:get_double: ") + simdjson::error_message(err);
  return hex64(d);
}
static string sj_print(double x) {
  simdjson::builder::string_builder sb;
  sb.append('[');
  sb.append(x);
  sb.append(']');
  std::string_view v;
  if (sb.view().get(v)) return "err:builder error";
  return strip_array(string(v));
}

// yyjson
static string yy_parse(const string &s) {
  string doc = "[" + s + "]";
  yyjson_read_err e;
  yyjson_doc *d = yyjson_read_opts(doc.data(), doc.size(), 0, nullptr, &e);
  if (!d) return string("err:") + (e.msg ? e.msg : "?") + " at " + std::to_string(e.pos);
  string r;
  yyjson_val *root = yyjson_doc_get_root(d);
  if (!yyjson_is_arr(root) || yyjson_arr_size(root) != 1) r = "err:not a one-element array";
  else {
    yyjson_val *v = yyjson_arr_get_first(root);
    if (!yyjson_is_num(v)) r = "err:element is not a number";
    else r = hex64(yyjson_get_num(v));
  }
  yyjson_doc_free(d);
  return r;
}
static string yy_print(double x) {
  yyjson_mut_doc *d = yyjson_mut_doc_new(nullptr);
  yyjson_mut_val *a = yyjson_mut_arr(d);
  yyjson_mut_doc_set_root(d, a);
  yyjson_mut_arr_add_real(d, a, x);
  size_t len; yyjson_write_err e;
  char *out = yyjson_mut_write_opts(d, 0, nullptr, &len, &e);
  string r = out ? strip_array(string(out, len)) : string("err:") + (e.msg ? e.msg : "?");
  free(out);
  yyjson_mut_doc_free(d);
  return r;
}

// cJSON (normal API cJSON_ParseWithLength: does NOT reject trailing bytes after the value)
static string cj_parse(const string &s) {
  string doc = "[" + s + "]";
  cJSON *j = cJSON_ParseWithLength(doc.data(), doc.size());
  if (!j) return "err:cJSON_Parse failed";
  string r;
  if (!cJSON_IsArray(j) || cJSON_GetArraySize(j) != 1) r = "err:not a one-element array";
  else {
    cJSON *v = cJSON_GetArrayItem(j, 0);
    if (!cJSON_IsNumber(v)) r = "err:element is not a number";
    else r = hex64(v->valuedouble);
  }
  cJSON_Delete(j);
  return r;
}
static string cj_print(double x) {
  cJSON *a = cJSON_CreateArray();
  cJSON_AddItemToArray(a, cJSON_CreateNumber(x));
  char *out = cJSON_PrintUnformatted(a);
  string r = out ? strip_array(out) : "err:cJSON_Print failed";
  free(out);
  cJSON_Delete(a);
  return r;
}

// jansson
static string ja_parse(const string &s) {
  string doc = "[" + s + "]";
  json_error_t e;
  json_t *j = json_loadb(doc.data(), doc.size(), 0, &e);
  if (!j) return string("err:") + e.text + " at " + std::to_string(e.position);
  string r;
  if (!json_is_array(j) || json_array_size(j) != 1) r = "err:not a one-element array";
  else {
    json_t *v = json_array_get(j, 0);
    if (!json_is_number(v)) r = "err:element is not a number";
    else r = hex64(json_number_value(v));
  }
  json_decref(j);
  return r;
}
static string ja_print(double x) {
  json_t *v = json_real(x);
  if (!v) return "err:json_real refused value";
  json_t *a = json_array();
  json_array_append_new(a, v);
  char *out = json_dumps(a, JSON_COMPACT);
  string r = out ? strip_array(out) : "err:json_dumps failed";
  free(out);
  json_decref(a);
  return r;
}

// json-c (glue in jsonc_impl.c)
static string jc_parse(const string &s) {
  string doc = "[" + s + "]";
  double d; char err[256];
  if (jc_parse_c(doc.data(), doc.size(), &d, err, sizeof err)) return string("err:") + err;
  return hex64(d);
}
static string jc_print(double x) {
  char out[512];
  if (jc_print_c(x, out, sizeof out)) return "err:json-c serialization failed";
  return strip_array(out);
}

// sajson (parse only; no serializer)
static string sa_parse(const string &s) {
  string doc = "[" + s + "]";
  std::vector<char> buf(doc.begin(), doc.end());
  const sajson::document d = sajson::parse(sajson::dynamic_allocation(),
                                           sajson::mutable_string_view(buf.size(), buf.data()));
  if (!d.is_valid()) return string("err:") + d.get_error_message_as_cstring() + " at " + std::to_string(d.get_error_column());
  const sajson::value root = d.get_root();
  if (root.get_type() != sajson::TYPE_ARRAY || root.get_length() != 1) return "err:not a one-element array";
  const sajson::value v = root.get_array_element(0);
  if (v.get_type() != sajson::TYPE_INTEGER && v.get_type() != sajson::TYPE_DOUBLE) return "err:element is not a number";
  return hex64(v.get_number_value());
}

static string nl_version() {
  return "nlohmann/json " + std::to_string(NLOHMANN_JSON_VERSION_MAJOR) + "." +
         std::to_string(NLOHMANN_JSON_VERSION_MINOR) + "." + std::to_string(NLOHMANN_JSON_VERSION_PATCH) +
         " (55f93686c01528224f448c19128836e7df245f72)";
}

static const std::vector<Impl> kImpls = {
  {"rapidjson", [] { return string("RapidJSON " RAPIDJSON_VERSION_STRING "+master@" PIN_RAPIDJSON " kParseDefaultFlags"); },
   rj_parse<rapidjson::kParseDefaultFlags>, rj_print},
  {"rapidjson-fullprec", [] { return string("RapidJSON " RAPIDJSON_VERSION_STRING "+master@" PIN_RAPIDJSON " kParseFullPrecisionFlag"); },
   rj_parse<rapidjson::kParseFullPrecisionFlag>, rj_print},
  {"nlohmann-json", nl_version, nl_parse, nl_print},
  {"simdjson", [] { return string("simdjson " SIMDJSON_VERSION " (e1aec421bdbb6c0c177ba2c7c8ebb353faa11f5b) DOM, kernel ") +
                    simdjson::get_active_implementation()->name(); }, sj_parse, sj_print},
  {"yyjson", [] { return string("yyjson " YYJSON_VERSION_STRING " (6447536015f3d600f3d65323b10976103b337ca7)"); }, yy_parse, yy_print},
  {"cjson", [] { return string("cJSON ") + cJSON_Version() + " (c859b25da02955fef659d658b8f324b5cde87be3)"; }, cj_parse, cj_print},
  {"jansson", [] { return string("jansson " JANSSON_VERSION " (dbb5fb3636e155fccfce4cd215de752779bd6971)"); }, ja_parse, ja_print},
  {"json-c", [] { return string("json-c ") + jc_version_c() + " (aa716cd8d663c976b99b0f30f102ee1d8ef63146)"; }, jc_parse, jc_print},
  {"sajson", [] { return string("sajson master@" PIN_SAJSON); }, sa_parse, nullptr},
};

// ---------------------------------------------------------------- protocol JSON reader
struct Req { string op; std::vector<string> s, b; bool ok = true; string err; };

struct Reader {
  const string &t; size_t i = 0; bool bad = false;
  explicit Reader(const string &x) : t(x) {}
  void ws() { while (i < t.size() && (t[i] == ' ' || t[i] == '\t' || t[i] == '\r' || t[i] == '\n')) i++; }
  static void utf8(string &o, uint32_t c) {  // WTF-8 (lone surrogates encoded as-is)
    if (c < 0x80) o += (char)c;
    else if (c < 0x800) { o += (char)(0xC0 | (c >> 6)); o += (char)(0x80 | (c & 63)); }
    else if (c < 0x10000) { o += (char)(0xE0 | (c >> 12)); o += (char)(0x80 | ((c >> 6) & 63)); o += (char)(0x80 | (c & 63)); }
    else { o += (char)(0xF0 | (c >> 18)); o += (char)(0x80 | ((c >> 12) & 63)); o += (char)(0x80 | ((c >> 6) & 63)); o += (char)(0x80 | (c & 63)); }
  }
  bool hex4(uint32_t &c) {
    if (i + 4 > t.size()) return false;
    c = 0;
    for (int k = 0; k < 4; k++) {
      char h = t[i++]; c <<= 4;
      if (h >= '0' && h <= '9') c |= h - '0';
      else if (h >= 'a' && h <= 'f') c |= h - 'a' + 10;
      else if (h >= 'A' && h <= 'F') c |= h - 'A' + 10;
      else return false;
    }
    return true;
  }
  bool str(string &o) {
    ws(); if (i >= t.size() || t[i] != '"') return false; i++;
    while (i < t.size()) {
      char c = t[i++];
      if (c == '"') return true;
      if (c != '\\') { o += c; continue; }
      if (i >= t.size()) return false;
      char e = t[i++];
      switch (e) {
        case '"': o += '"'; break; case '\\': o += '\\'; break; case '/': o += '/'; break;
        case 'b': o += '\b'; break; case 'f': o += '\f'; break; case 'n': o += '\n'; break;
        case 'r': o += '\r'; break; case 't': o += '\t'; break;
        case 'u': {
          uint32_t c1; if (!hex4(c1)) return false;
          if (c1 >= 0xD800 && c1 < 0xDC00 && i + 6 <= t.size() && t[i] == '\\' && t[i + 1] == 'u') {
            size_t save = i; i += 2; uint32_t c2;
            if (hex4(c2) && c2 >= 0xDC00 && c2 < 0xE000) { utf8(o, 0x10000 + ((c1 - 0xD800) << 10) + (c2 - 0xDC00)); break; }
            i = save;
          }
          utf8(o, c1); break;
        }
        default: return false;
      }
    }
    return false;
  }
  bool skip_value() {  // skip any JSON value (for unknown keys)
    ws(); if (i >= t.size()) return false;
    char c = t[i];
    if (c == '"') { string d; return str(d); }
    if (c == '[' || c == '{') {
      char close = c == '[' ? ']' : '}'; i++; ws();
      if (i < t.size() && t[i] == close) { i++; return true; }
      while (true) {
        if (close == '}') { string k; if (!str(k)) return false; ws(); if (i >= t.size() || t[i] != ':') return false; i++; }
        if (!skip_value()) return false;
        ws(); if (i >= t.size()) return false;
        if (t[i] == ',') { i++; continue; }
        if (t[i] == close) { i++; return true; }
        return false;
      }
    }
    while (i < t.size() && t[i] != ',' && t[i] != '}' && t[i] != ']' && t[i] != ' ') i++;
    return true;
  }
  bool strarr(std::vector<string> &v) {
    ws(); if (i >= t.size() || t[i] != '[') return false; i++; ws();
    if (i < t.size() && t[i] == ']') { i++; return true; }
    while (true) {
      string s; if (!str(s)) return false; v.push_back(std::move(s));
      ws(); if (i >= t.size()) return false;
      if (t[i] == ',') { i++; continue; }
      if (t[i] == ']') { i++; return true; }
      return false;
    }
  }
  Req req() {
    Req r;
    ws(); if (i >= t.size() || t[i] != '{') { r.ok = false; r.err = "request is not an object"; return r; }
    i++; ws();
    if (i < t.size() && t[i] == '}') return r;
    while (true) {
      string k; if (!str(k)) { r.ok = false; r.err = "bad key"; return r; }
      ws(); if (i >= t.size() || t[i] != ':') { r.ok = false; r.err = "expected ':'"; return r; }
      i++;
      bool good;
      if (k == "op") good = str(r.op);
      else if (k == "s") good = strarr(r.s);
      else if (k == "b") good = strarr(r.b);
      else good = skip_value();
      if (!good) { r.ok = false; r.err = "bad value for key " + k; return r; }
      ws(); if (i >= t.size()) { r.ok = false; r.err = "truncated"; return r; }
      if (t[i] == ',') { i++; continue; }
      if (t[i] == '}') return r;
      r.ok = false; r.err = "expected ',' or '}'"; return r;
    }
  }
};

static void jstr(string &o, const string &s) {
  o += '"';
  for (unsigned char c : s) {
    if (c == '"') o += "\\\"";
    else if (c == '\\') o += "\\\\";
    else if (c < 0x20 || c >= 0x7f) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); o += b; }  // bytes as code units (ASCII-safe)
    else o += (char)c;
  }
  o += '"';
}

static const Impl *g_impl;

static string handle(const string &line) {
  Reader rd(line);
  Req r = rd.req();
  string o;
  if (!r.ok) { o = "{\"error\":"; jstr(o, r.err); o += "}"; return o; }
  if (r.op == "info") {
    o = "{\"impl\":"; jstr(o, g_impl->version());
    o += ",\"ops\":[\"parse64\"";
    if (g_impl->print64) o += ",\"print64\"";
    o += "],\"grammar\":\"json\"}";
    return o;
  }
  std::vector<string> res;
  if (r.op == "parse64") {
    for (auto &s : r.s) {
      string x;
      try { x = g_impl->parse64(s); } catch (std::exception &e) { x = string("err:exception: ") + e.what(); }
      catch (...) { x = "err:unknown exception"; }
      res.push_back(std::move(x));
    }
  } else if (r.op == "print64" && g_impl->print64) {
    for (auto &b : r.b) {
      double d; string x;
      if (!unhex64(b, d)) x = "err:bad bits " + b;
      else {
        try { x = g_impl->print64(d); } catch (std::exception &e) { x = string("err:exception: ") + e.what(); }
        catch (...) { x = "err:unknown exception"; }
      }
      res.push_back(std::move(x));
    }
  } else {
    o = "{\"error\":"; jstr(o, "unsupported op: " + r.op); o += "}"; return o;
  }
  o = "{\"r\":[";
  for (size_t k = 0; k < res.size(); k++) { if (k) o += ','; jstr(o, res[k]); }
  o += "]}";
  return o;
}

static void *loop(void *) {
  string line;
  int ch;
  while (true) {
    line.clear();
    while ((ch = getchar_unlocked()) != EOF && ch != '\n') line += (char)ch;
    if (ch == EOF && line.empty()) break;
    size_t a = line.find_first_not_of(" \t\r");
    if (a != string::npos) {
      string out = handle(line);
      fwrite(out.data(), 1, out.size(), stdout);
      fputc('\n', stdout);
      fflush(stdout);
    }
    if (ch == EOF) break;
  }
  return nullptr;
}

int main(int argc, char **argv) {
  if (argc < 2) {
    fprintf(stderr, "usage: %s <impl>\nimpls:", argv[0]);
    for (auto &i : kImpls) fprintf(stderr, " %s", i.name);
    fprintf(stderr, "\n");
    return 2;
  }
  for (auto &i : kImpls) if (!strcmp(i.name, argv[1])) g_impl = &i;
  if (!g_impl) { fprintf(stderr, "unknown impl %s\n", argv[1]); return 2; }
  // Run on a big stack so deeply nested syntax-corpus inputs cannot overflow recursive parsers.
  pthread_attr_t at; pthread_attr_init(&at);
  pthread_attr_setstacksize(&at, (size_t)1 << 30);
  pthread_t th;
  if (pthread_create(&th, &at, loop, nullptr) != 0) loop(nullptr);
  else pthread_join(th, nullptr);
  return 0;
}
