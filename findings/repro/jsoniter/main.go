// json-iterator/go v1.1.12 (ConfigDefault): decoding a float32 that is followed by more
// input (here: an array element) takes a fast path that misrounds inputs
// just below a float32 halfway point. The same text at end of input is correct;
// encoding/json is correct in both cases.
package main

import (
	stdjson "encoding/json"
	"fmt"
	"math"

	jsoniter "github.com/json-iterator/go"
)

func main() {
	for _, s := range []string{"136352542719.99999", "1099511595007.99999", "35184371040255.99999"} {
		var a, b float32
		var av []float32
		ea := jsoniter.ConfigDefault.Unmarshal([]byte(s), &a)
		eav := jsoniter.ConfigDefault.Unmarshal([]byte("["+s+"]"), &av)
		eb := stdjson.Unmarshal([]byte(s), &b)
		fmt.Printf("%-22s jsoniter float32 %#08x err=%v | jsoniter []float32 %#08x err=%v | encoding/json %#08x err=%v\n", s,
			math.Float32bits(a), ea, math.Float32bits(av[0]), eav, math.Float32bits(b), eb)
	}
}
