# Ruby Float() / String#to_f / JSON.parse: significant digits after the 60th
# (DBL_DIG*4 in missing/dtoa.c) are silently dropped, so exact or near halfway
# inputs with long fractions are misrounded.
require "json"
def bits(x) = [x].pack("G").unpack1("Q>").to_s(16).rjust(16, "0")
# exact binary64 tie (62 significant digits); round-half-even gives ...bc
s = "9.5041134688445496657042980373955474930332650594873745564762112e61"
puts "Float()      #{bits(Float(s))}"
puts "to_f         #{bits(s.to_f)}"
puts "JSON.parse   #{bits(JSON.parse("[#{s}]")[0])}"
puts "integer form #{bits(Float("95041134688445496657042980373955474930332650594873745564762112"))}"
puts "correct      4ccd927690a932bc"
# exponent clamp (shared with PHP, from David Gay's strtod): 20000-digit mantissa
t = "1" + "0" * 20000 + "e-20000"
puts "1 + 20000 zeros + e-20000 -> #{Float(t)} (correct 1.0)"
puts RUBY_DESCRIPTION
