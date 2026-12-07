// goccy/go-json: decoding into float32 rounds twice (decimal -> float64 -> float32),
// and rejects a value that rounds to math.MaxFloat32. encoding/json gets all three right.
package main

import (
	stdjson "encoding/json"
	"fmt"
	"math"

	"github.com/goccy/go-json"
)

func main() {
	for _, s := range []string{
		"1.00000005960464477550",  // just above 1 + 2^-24 (halfway)  -> 0x3f800001
		"7.038531e-26",            // -> 0x15ae43fd
		"3.4028235677973366e38",   // just below MaxFloat32 + half ulp -> 0x7f7fffff
	} {
		var g, w float32
		ge := json.Unmarshal([]byte(s), &g)
		we := stdjson.Unmarshal([]byte(s), &w)
		fmt.Printf("%-24s goccy: %#08x err=%v | encoding/json: %#08x err=%v\n",
			s, math.Float32bits(g), ge, math.Float32bits(w), we)
	}
}
