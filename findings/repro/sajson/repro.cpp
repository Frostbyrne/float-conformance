// sajson: a long but ordinary number parses to NaN; subnormals flush to 0.
// Build: c++ -std=c++17 -O2 -I<sajson>/include repro.cpp -o repro
#include <cstdio>
#include <cstring>
#include <string>
#include "sajson.h"

static void run(const std::string& num, const char* want) {
    std::string doc = "[" + num + "]";
    const sajson::document& d = sajson::parse(sajson::dynamic_allocation(), sajson::mutable_string_view(doc.size(), &doc[0]));
    if (!d.is_valid()) { std::printf("parse error: %s\n", d.get_error_message_as_cstring()); return; }
    double v = d.get_root().get_array_element(0).get_number_value();
    unsigned long long b; std::memcpy(&b, &v, 8);
    std::printf("len=%-4zu %.40s%s -> 0x%016llx  (correct %s)\n", num.size(), num.c_str(), num.size() > 40 ? "..." : "", b, want);
}

int main() {
    run("0.1" + std::string(800, '0') + "1", "0x3fb999999999999a");
    run("4.9406564584124654e-324", "0x0000000000000001");
    run("2.2250738585072011e-308", "0x000fffffffffffff");
    run("1.7976931348623158e308", "0x7fefffffffffffff");
}
