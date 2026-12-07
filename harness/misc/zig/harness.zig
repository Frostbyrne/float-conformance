// float-conformance harness for Zig std (pinned: Zig 0.15.1).
// argv[1]: "zig-std"     parse64/parse32 via std.fmt.parseFloat, print via "{}" (== "{d}", the default)
//          "zig-std-sci" print64/print32 via "{e}" (shortest scientific); no parse ops (same parser)
const std = @import("std");

const Req = struct {
    op: []const u8,
    s: ?[]const []const u8 = null,
    b: ?[]const []const u8 = null,
};

fn writeJsonStr(w: *std.Io.Writer, s: []const u8) !void {
    try w.writeByte('"');
    for (s) |c| {
        switch (c) {
            '"' => try w.writeAll("\\\""),
            '\\' => try w.writeAll("\\\\"),
            0...0x1f, 0x7f...0xff => try w.print("\\u{x:0>4}", .{c}),
            else => try w.writeByte(c),
        }
    }
    try w.writeByte('"');
}

fn parseHex(comptime U: type, s: []const u8) ?U {
    if (s.len < 3 or s[0] != '0' or (s[1] != 'x' and s[1] != 'X')) return null;
    return std.fmt.parseInt(U, s[2..], 16) catch null;
}

pub fn main() !void {
    const gpa = std.heap.c_allocator;

    var args = try std.process.argsWithAllocator(gpa);
    _ = args.next();
    const name = args.next() orelse "zig-std";
    const sci = std.mem.eql(u8, name, "zig-std-sci");
    if (!sci and !std.mem.eql(u8, name, "zig-std")) {
        std.debug.print("unknown impl {s}\n", .{name});
        std.process.exit(2);
    }

    var inbuf: [1 << 16]u8 = undefined;
    var in = std.fs.File.stdin().reader(&inbuf);
    var outbuf: [1 << 16]u8 = undefined;
    var outw = std.fs.File.stdout().writer(&outbuf);
    const w = &outw.interface;

    var line: std.Io.Writer.Allocating = .init(gpa);
    defer line.deinit();

    while (true) {
        line.clearRetainingCapacity();
        const n = in.interface.streamDelimiterEnding(&line.writer, '\n') catch break;
        const got_nl = blk: {
            _ = in.interface.takeByte() catch break :blk false;
            break :blk true;
        };
        if (n == 0 and !got_nl) break;
        const text = std.mem.trim(u8, line.written(), " \r\t");
        if (text.len == 0) continue;

        var arena_state = std.heap.ArenaAllocator.init(gpa);
        defer arena_state.deinit();
        const arena = arena_state.allocator();

        const req = std.json.parseFromSliceLeaky(Req, arena, text, .{ .ignore_unknown_fields = true }) catch |e| {
            try w.print("{{\"error\":\"bad request: {s}\"}}\n", .{@errorName(e)});
            try w.flush();
            continue;
        };
        const op = req.op;
        if (std.mem.eql(u8, op, "info")) {
            if (sci) {
                try w.writeAll("{\"impl\":\"zig-std-sci (Zig 0.15.1 std.fmt {e})\",\"ops\":[\"print64\",\"print32\"]}\n");
            } else {
                try w.writeAll("{\"impl\":\"zig-std (Zig 0.15.1 std.fmt.parseFloat / {})\",\"ops\":[\"parse64\",\"parse32\",\"print64\",\"print32\"]}\n");
            }
        } else if (!sci and (std.mem.eql(u8, op, "parse64") or std.mem.eql(u8, op, "parse32"))) {
            const is64 = op[5] == '6';
            try w.writeAll("{\"r\":[");
            const ss = req.s orelse &[_][]const u8{};
            for (ss, 0..) |s, i| {
                if (i != 0) try w.writeByte(',');
                if (is64) {
                    if (std.fmt.parseFloat(f64, s)) |x| {
                        try w.print("\"0x{x:0>16}\"", .{@as(u64, @bitCast(x))});
                    } else |e| try w.print("\"err:{s}\"", .{@errorName(e)});
                } else {
                    if (std.fmt.parseFloat(f32, s)) |x| {
                        try w.print("\"0x{x:0>8}\"", .{@as(u32, @bitCast(x))});
                    } else |e| try w.print("\"err:{s}\"", .{@errorName(e)});
                }
            }
            try w.writeAll("]}\n");
        } else if (std.mem.eql(u8, op, "print64") or std.mem.eql(u8, op, "print32")) {
            const is64 = op[5] == '6';
            var fb: [std.fmt.float.bufferSize(.decimal, f64) + 64]u8 = undefined;
            try w.writeAll("{\"r\":[");
            const bs = req.b orelse &[_][]const u8{};
            for (bs, 0..) |b, i| {
                if (i != 0) try w.writeByte(',');
                const txt: ?[]const u8 = if (is64) blk: {
                    const u = parseHex(u64, b) orelse break :blk null;
                    const x: f64 = @bitCast(u);
                    break :blk (if (sci) std.fmt.bufPrint(&fb, "{e}", .{x}) else std.fmt.bufPrint(&fb, "{}", .{x})) catch null;
                } else blk: {
                    const u = parseHex(u32, b) orelse break :blk null;
                    const x: f32 = @bitCast(u);
                    break :blk (if (sci) std.fmt.bufPrint(&fb, "{e}", .{x}) else std.fmt.bufPrint(&fb, "{}", .{x})) catch null;
                };
                if (txt) |t| try writeJsonStr(w, t) else try w.writeAll("\"err:bad bits or format failure\"");
            }
            try w.writeAll("]}\n");
        } else {
            try w.writeAll("{\"error\":\"unsupported op\"}\n");
        }
        try w.flush();
    }
}
