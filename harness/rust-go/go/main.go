// float-conformance harness for Go implementations. Impl selected by os.Args[1].
package main

import (
	"bufio"
	stdjson "encoding/json"
	"fmt"
	"math"
	"os"
	"runtime"
	"runtime/debug"
	"strconv"
	"strings"

	goccy "github.com/goccy/go-json"
	jsoniter "github.com/json-iterator/go"
)

type impl struct {
	name, grammar          string
	module                 string // module path for version lookup ("" = std)
	parse64, parse32       func(string) (string, error)
	print64                func(float64) (string, error)
	print32                func(float32) (string, error)
}

func hex64(x float64) string { return fmt.Sprintf("0x%016x", math.Float64bits(x)) }
func hex32(x float32) string { return fmt.Sprintf("0x%08x", math.Float32bits(x)) }

func stripArray(t string) (string, error) {
	t2 := strings.TrimSpace(t)
	if len(t2) >= 2 && t2[0] == '[' && t2[len(t2)-1] == ']' {
		in := strings.TrimSpace(t2[1 : len(t2)-1])
		if in == "" {
			return "", fmt.Errorf("empty serialization: %s", t)
		}
		return in, nil
	}
	return "", fmt.Errorf("unexpected serialization: %s", t)
}

type codec struct {
	unmarshal func([]byte, any) error
	marshal   func(any) ([]byte, error)
}

func jsonImpl(name, module string, c codec) impl {
	return impl{
		name: name, grammar: "json", module: module,
		parse64: func(s string) (string, error) {
			var v []float64
			if err := c.unmarshal([]byte("["+s+"]"), &v); err != nil {
				return "", err
			}
			if len(v) != 1 {
				return "", fmt.Errorf("not a one-element array")
			}
			return hex64(v[0]), nil
		},
		parse32: func(s string) (string, error) {
			var v []float32
			if err := c.unmarshal([]byte("["+s+"]"), &v); err != nil {
				return "", err
			}
			if len(v) != 1 {
				return "", fmt.Errorf("not a one-element array")
			}
			return hex32(v[0]), nil
		},
		print64: func(x float64) (string, error) {
			b, err := c.marshal([]float64{x})
			if err != nil {
				return "", err
			}
			return stripArray(string(b))
		},
		print32: func(x float32) (string, error) {
			b, err := c.marshal([]float32{x})
			if err != nil {
				return "", err
			}
			return stripArray(string(b))
		},
	}
}

var impls = []impl{
	{
		name: "go-strconv", grammar: "general",
		parse64: func(s string) (string, error) {
			x, err := strconv.ParseFloat(s, 64)
			if err != nil {
				return "", err
			}
			return hex64(x), nil
		},
		parse32: func(s string) (string, error) {
			x, err := strconv.ParseFloat(s, 32)
			if err != nil {
				return "", err
			}
			return hex32(float32(x)), nil
		},
		print64: func(x float64) (string, error) { return strconv.FormatFloat(x, 'g', -1, 64), nil },
		print32: func(x float32) (string, error) { return strconv.FormatFloat(float64(x), 'g', -1, 32), nil },
	},
	jsonImpl("go-encoding-json", "", codec{stdjson.Unmarshal, stdjson.Marshal}),
	jsonImpl("go-goccy-json", "github.com/goccy/go-json", codec{goccy.Unmarshal, goccy.Marshal}),
	// package-level jsoniter.Unmarshal/Marshal = jsoniter.ConfigDefault
	jsonImpl("go-jsoniter", "github.com/json-iterator/go", codec{jsoniter.Unmarshal, jsoniter.Marshal}),
}

func modVersion(path string) string {
	if path == "" {
		return "std"
	}
	if bi, ok := debug.ReadBuildInfo(); ok {
		for _, d := range bi.Deps {
			if d.Path == path {
				return d.Path + " " + d.Version + " " + d.Sum
			}
		}
	}
	return path + " unknown"
}

func safe(f func() (string, error)) (out string) {
	defer func() {
		if p := recover(); p != nil {
			out = fmt.Sprintf("err:panic %v", p)
		}
	}()
	s, err := f()
	if err != nil {
		return "err:" + err.Error()
	}
	return s
}

type request struct {
	Op string   `json:"op"`
	S  []string `json:"s"`
	B  []string `json:"b"`
}

func handle(im *impl, line []byte) (resp any) {
	defer func() {
		if p := recover(); p != nil {
			resp = map[string]any{"error": fmt.Sprintf("panic: %v", p)}
		}
	}()
	var req request
	if err := stdjson.Unmarshal(line, &req); err != nil {
		return map[string]any{"error": "bad request: " + err.Error()}
	}
	unsup := map[string]any{"error": "unsupported op"}
	r := []string{}
	switch req.Op {
	case "info":
		ops := []string{}
		if im.parse64 != nil {
			ops = append(ops, "parse64")
		}
		if im.parse32 != nil {
			ops = append(ops, "parse32")
		}
		if im.print64 != nil {
			ops = append(ops, "print64")
		}
		if im.print32 != nil {
			ops = append(ops, "print32")
		}
		return map[string]any{"impl": fmt.Sprintf("%s [%s; %s]", im.name, runtime.Version(), modVersion(im.module)),
			"ops": ops, "grammar": im.grammar}
	case "parse64", "parse32":
		f := im.parse64
		if req.Op == "parse32" {
			f = im.parse32
		}
		if f == nil {
			return unsup
		}
		for _, s := range req.S {
			s := s
			r = append(r, safe(func() (string, error) { return f(s) }))
		}
	case "print64":
		if im.print64 == nil {
			return unsup
		}
		for _, b := range req.B {
			b := b
			r = append(r, safe(func() (string, error) {
				h, ok := strings.CutPrefix(b, "0x")
				if !ok || len(h) != 16 {
					return "", fmt.Errorf("bad bits")
				}
				u, err := strconv.ParseUint(h, 16, 64)
				if err != nil {
					return "", fmt.Errorf("bad bits")
				}
				return im.print64(math.Float64frombits(u))
			}))
		}
	case "print32":
		if im.print32 == nil {
			return unsup
		}
		for _, b := range req.B {
			b := b
			r = append(r, safe(func() (string, error) {
				h, ok := strings.CutPrefix(b, "0x")
				if !ok || len(h) != 8 {
					return "", fmt.Errorf("bad bits")
				}
				u, err := strconv.ParseUint(h, 16, 32)
				if err != nil {
					return "", fmt.Errorf("bad bits")
				}
				return im.print32(math.Float32frombits(uint32(u)))
			}))
		}
	default:
		return map[string]any{"error": "unknown op " + req.Op}
	}
	return map[string]any{"r": r}
}

func main() {
	var im *impl
	names := []string{}
	for i := range impls {
		names = append(names, impls[i].name)
		if len(os.Args) > 1 && impls[i].name == os.Args[1] {
			im = &impls[i]
		}
	}
	if im == nil {
		fmt.Fprintf(os.Stderr, "usage: %s <impl>; available: %s\n", os.Args[0], strings.Join(names, " "))
		os.Exit(2)
	}
	in := bufio.NewReaderSize(os.Stdin, 1<<20)
	out := bufio.NewWriterSize(os.Stdout, 1<<20)
	for {
		line, err := in.ReadBytes('\n')
		if len(strings.TrimSpace(string(line))) > 0 {
			resp := handle(im, line)
			b, e := stdjson.Marshal(resp)
			if e != nil {
				b = []byte(`{"error":"marshal failed"}`)
			}
			out.Write(b)
			out.WriteByte('\n')
			out.Flush()
		}
		if err != nil {
			break
		}
	}
}
