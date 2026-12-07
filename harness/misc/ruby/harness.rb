# float-conformance harness for Ruby.
# ruby-float: parse = Kernel#Float(s) (strict; raises on garbage); print = Float#to_s
# ruby-json:  parse = JSON.parse("[" + s + "]") (Integer results -> to_f); print = JSON.generate([x])
require 'json'
impl = ARGV[0] || 'ruby-float'
$stdout.sync = false
def bits64(x) = '0x' + [x].pack('G').unpack1('H*')
def unbits64(h)
  return nil unless h.is_a?(String) && h =~ /\A0[xX]\h{16}\z/
  [h[2..]].pack('H*').unpack1('G')
end
STDIN.each_line do |line|
  next if line.strip.empty?
  resp = begin
    req = JSON.parse(line)
    case req['op']
    when 'info'
      { 'impl' => "#{impl} (ruby #{RUBY_VERSION}p#{RUBY_PATCHLEVEL}#{impl == 'ruby-json' ? " json #{JSON::VERSION}" : ''})",
        'ops' => %w[parse64 print64], 'grammar' => impl == 'ruby-json' ? 'json' : 'general' }
    when 'parse64'
      { 'r' => req['s'].map do |s|
          begin
            if impl == 'ruby-json'
              v = JSON.parse('[' + s + ']')
              next 'err:not a single value' unless v.is_a?(Array) && v.size == 1
              v = v[0]
              v = v.to_f if v.is_a?(Integer)
              next "err:not a number (#{v.class})" unless v.is_a?(Float)
              bits64(v)
            else
              bits64(Float(s))
            end
          rescue Exception => e
            "err:#{e.class}: #{e.message[0, 200]}".scrub
          end
        end }
    when 'print64'
      { 'r' => req['b'].map do |b|
          begin
            x = unbits64(b)
            next 'err:bad bits' if x.nil?
            impl == 'ruby-json' ? JSON.generate([x])[1...-1] : x.to_s
          rescue Exception => e
            "err:#{e.class}: #{e.message[0, 200]}".scrub
          end
        end }
    else
      { 'error' => 'unsupported op' }
    end
  rescue Exception => e
    { 'error' => "bad request: #{e.class}" }
  end
  $stdout.write(JSON.generate(resp), "\n")
  $stdout.flush
end
