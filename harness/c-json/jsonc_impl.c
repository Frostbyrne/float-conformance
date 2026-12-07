/* json-c glue, in its own C translation unit because json-c's headers clash with
 * jansson's (both define json_type / json_object). */
#include <stdio.h>
#include <string.h>
#include "json-c/json.h"

const char *jc_version_c(void) { return json_c_version(); }

/* Same semantics as json_tokener_parse (trailing bytes after the top-level value are
 * ignored) but length-aware. Returns 0 and sets *out on success; else writes err. */
int jc_parse_c(const char *buf, size_t len, double *out, char *err, size_t errlen) {
  json_tokener *tok = json_tokener_new();
  json_object *j = json_tokener_parse_ex(tok, buf, (int)len);
  enum json_tokener_error jerr = json_tokener_get_error(tok);
  json_tokener_free(tok);
  if (jerr != json_tokener_success || !j) {
    if (j) json_object_put(j);
    snprintf(err, errlen, "%s", jerr == json_tokener_continue ? "incomplete input" : json_tokener_error_desc(jerr));
    return 1;
  }
  int rc = 0;
  if (!json_object_is_type(j, json_type_array) || json_object_array_length(j) != 1) {
    snprintf(err, errlen, "not a one-element array"); rc = 1;
  } else {
    json_object *v = json_object_array_get_idx(j, 0);
    if (!(json_object_is_type(v, json_type_double) || json_object_is_type(v, json_type_int))) {
      snprintf(err, errlen, "element is not a number"); rc = 1;
    } else {
      *out = json_object_get_double(v);
    }
  }
  json_object_put(j);
  return rc;
}

/* Serializes [x] with JSON_C_TO_STRING_PLAIN into out. Returns 0 on success. */
int jc_print_c(double x, char *out, size_t outlen) {
  json_object *a = json_object_new_array();
  json_object_array_add(a, json_object_new_double(x));
  const char *s = json_object_to_json_string_ext(a, JSON_C_TO_STRING_PLAIN);
  int rc = 1;
  if (s && strlen(s) < outlen) { strcpy(out, s); rc = 0; }
  json_object_put(a);
  return rc;
}
