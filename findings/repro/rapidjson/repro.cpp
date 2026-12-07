// RapidJSON (kParseFullPrecisionFlag): digits beyond the 768th significant digit are
// dropped without remembering that they were non-zero, so an input just above a
// halfway point is rounded as an exact tie (to even, i.e. down).
// Build: c++ -O2 -I<rapidjson>/include repro.cpp -o repro
#include <cstdio>
#include <cstring>
#include <string>
#include "rapidjson/document.h"

int main() {
    // 1 + 2^-53 exactly (halfway between 1.0 and 1.0000000000000002), then a non-zero
    // digit far out: the value is above the midpoint, so it must round UP.
    std::string s = "1.00000000000000011102230246251565404236316680908203125";
    s += std::string(750, '0');
    s += "1";
    rapidjson::Document d;
    d.Parse<rapidjson::kParseFullPrecisionFlag>(s.c_str());
    if (d.HasParseError()) { std::printf("parse error %d\n", (int)d.GetParseError()); return 1; }
    double v = d.GetDouble();
    unsigned long long b; std::memcpy(&b, &v, 8);
    std::printf("len=%zu  kParseFullPrecisionFlag -> 0x%016llx (%.17g)\n", s.size(), b, v);
    std::printf("correct                       -> 0x3ff0000000000001 (1.0000000000000002)\n");
    // Control: same value with only 1 zero before the final 1 parses correctly.
    std::string t = "1.00000000000000011102230246251565404236316680908203125" "01";
    d.Parse<rapidjson::kParseFullPrecisionFlag>(t.c_str());
    v = d.GetDouble(); std::memcpy(&b, &v, 8);
    std::printf("short control  -> 0x%016llx\n", b);
}
