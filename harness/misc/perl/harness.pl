#!/usr/bin/perl
# float-conformance harness for Perl numeric conversion (parse only).
# perl-num: parse = looks_like_number($s) ? SvNV($s) (via pack "d") : reject.  ("0 + $s" is not used:
# pp_add's integer path turns -0.0 into +0.)  Perl's default stringification of
# doubles is "%.15g" (not round-trip), so print64 is not offered.
use strict; use warnings; no warnings 'numeric';
use JSON::PP (); use Scalar::Util qw(looks_like_number); use Config;
my $impl = $ARGV[0] // 'perl-num';
my $json = JSON::PP->new->canonical;
$| = 1;
sub bits64 { return '0x' . unpack('H*', pack('d>', $_[0])); }
while (my $line = <STDIN>) {
    next if $line =~ /^\s*$/;
    my $resp = eval {
        my $req = $json->decode($line);
        my $op = $req->{op} // '';
        if ($op eq 'info') {
            { impl => sprintf('%s (perl %vd, d_strtod=%s)', $impl, $^V, $Config{d_strtod} // ''), ops => ['parse64'] };
        } elsif ($op eq 'parse64') {
            my @r;
            for my $s (@{ $req->{s} }) {
                my $v = eval {
                    looks_like_number($s) ? bits64($s) : 'err:not looks_like_number';   # pack 'd' numifies via SvNV (no IV-preferring arithmetic, keeps -0.0)
                };
                push @r, defined $v ? $v : 'err:exception';
            }
            { r => \@r };
        } else {
            { error => 'unsupported op' };
        }
    };
    $resp = { error => 'bad request' } unless defined $resp;
    print $json->encode($resp), "\n";
}
