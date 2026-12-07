// Repro: strconv.ParseFloat misparses decimal inputs with more than 800
// digits before the decimal point (or no decimal point) when the slow path runs.
package main

import (
	"fmt"
	"math"
	"strconv"
	"strings"
)

func main() {
	// 1 + 2^-53 (exact halfway between 1 and nextafter(1)) written as an
	// integer with 855 digits, plus a trailing 1 so it is just above halfway,
	// then scaled back with e-855. Correctly rounded result: 1.0000000000000002
	// (bits 0x3ff0000000000001).
	half := "100000000000000011102230246251565404236316680908203125"
	digits := half + strings.Repeat("0", 800) + "1"
	s := digits + "e-" + strconv.Itoa(len(digits)-1)
	f, err := strconv.ParseFloat(s, 64)
	fmt.Printf("len=%d  ParseFloat -> %v (bits %#016x) err=%v\n", len(s), f, math.Float64bits(f), err)
	fmt.Printf("expected       -> %v (bits %#016x)\n", math.Nextafter(1, 2), math.Float64bits(math.Nextafter(1, 2)))

	// Same value with the decimal point placed after the first digit: correct.
	s2 := "1." + digits[1:] + "e0"
	f2, _ := strconv.ParseFloat(s2, 64)
	fmt.Printf("1.xxx form     -> %v (bits %#016x)\n", f2, math.Float64bits(f2))
}
