#version 330

struct Hit
{
    bool found;
    float t;
    ivec2 cell;
    vec3 way;
    bool wall;
    bool edge;
};

struct Push
{
    vec4 box;
    vec4 eye;
    vec4 right;
    vec4 forward;
    vec4 world;
    vec4 sizes;
    vec4 sun;
    vec4 look;
};

uniform Push push;

uniform sampler2D tex;

in vec2 v_at;
layout(location = 0) out vec4 frag;
ivec2 size;

ivec2 inside(ivec2 c)
{
    return clamp(c, ivec2(0), size - ivec2(1));
}

float height_16(vec2 bytes)
{
    return (((floor((bytes.x * 255.0) + 0.5) * 256.0) + floor((bytes.y * 255.0) + 0.5)) / 65535.0) * push.sizes.w;
}

vec2 heights(ivec2 c)
{
    ivec2 param = c;
    vec4 h = texelFetch(tex, inside(param) + ivec2(size.x, 0), 0);
    vec2 param_1 = h.xy;
    vec2 param_2 = h.zw;
    return vec2(height_16(param_1) + push.sizes.z, height_16(param_2));
}

float highest(ivec2 c)
{
    vec2 param = texelFetch(tex, ivec2(c.x / 16, size.y + (c.y / 16)), 0).xy;
    return height_16(param) + push.sizes.z;
}

vec2 top_slope(ivec2 c, float top)
{
    vec2 s = vec2(0.0);
    float _516;
    float _525;
    for (int k = 0; k < 2; k++)
    {
        bvec2 _461 = bvec2(k == 0);
        ivec2 way = ivec2(_461.x ? ivec2(1, 0).x : ivec2(0, 1).x, _461.y ? ivec2(1, 0).y : ivec2(0, 1).y);
        ivec2 param = c + way;
        vec2 a = heights(param);
        ivec2 param_1 = c - way;
        vec2 b = heights(param_1);
        float up = (a.x + a.y) - top;
        float down = (top - b.x) - b.y;
        bool _494 = a.y > 0.0;
        bool _501;
        if (_494)
        {
            _501 = abs(up) < 2.599999904632568359375;
        }
        else
        {
            _501 = _494;
        }
        bool ahead = _501;
        bool _505 = b.y > 0.0;
        bool _511;
        if (_505)
        {
            _511 = abs(down) < 2.599999904632568359375;
        }
        else
        {
            _511 = _505;
        }
        bool behind = _511;
        if (ahead && behind)
        {
            _516 = (up + down) * 0.5;
        }
        else
        {
            if (ahead)
            {
                _525 = up;
            }
            else
            {
                _525 = behind ? down : 0.0;
            }
            _516 = _525;
        }
        s[k] = _516;
    }
    return s;
}

float top_at(vec2 p, ivec2 c, float top, vec2 slope)
{
    vec2 q = p - vec2(0.5);
    ivec2 b = ivec2(floor(q));
    vec2 f = q - vec2(b);
    float own = top + dot(slope, (p - vec2(c)) - vec2(0.5));
    float h[4];
    float _604;
    for (int k = 0; k < 4; k++)
    {
        ivec2 param = b + ivec2(k & 1, k >> 1);
        vec2 a = heights(param);
        bool _591 = a.y > 0.0;
        bool _603;
        if (_591)
        {
            _603 = abs((a.x + a.y) - top) < 2.599999904632568359375;
        }
        else
        {
            _603 = _591;
        }
        if (_603)
        {
            _604 = a.x + a.y;
        }
        else
        {
            _604 = own;
        }
        h[k] = _604;
    }
    return mix(mix(h[0], h[1], f.x), mix(h[2], h[3], f.x), f.y);
}

float ground_at(vec2 p)
{
    vec2 q = p - vec2(0.5);
    ivec2 c = ivec2(floor(q));
    vec2 f = q - vec2(c);
    ivec2 param = c;
    ivec2 param_1 = c + ivec2(1, 0);
    ivec2 param_2 = c + ivec2(0, 1);
    ivec2 param_3 = c + ivec2(1);
    return mix(mix(heights(param).x, heights(param_1).x, f.x), mix(heights(param_2).x, heights(param_3).x, f.x), f.y);
}

Hit follow(vec3 from, vec3 dir, float far, int most)
{
    Hit h = Hit(false, far, ivec2(0), vec3(0.0, 1.0, 0.0), false, false);
    bvec3 _737 = lessThan(abs(dir), vec3(9.9999999747524270787835121154785e-07));
    vec3 safe = vec3(_737.x ? vec3(9.9999999747524270787835121154785e-07).x : dir.x, _737.y ? vec3(9.9999999747524270787835121154785e-07).y : dir.y, _737.z ? vec3(9.9999999747524270787835121154785e-07).z : dir.z);
    vec3 lo = vec3(0.0, push.sizes.z - 26.0, 0.0);
    vec3 hi = vec3(push.sizes.x, push.sizes.z + push.sizes.w, push.sizes.y);
    vec3 a = (lo - from) / safe;
    vec3 b = (hi - from) / safe;
    vec3 enter = min(a, b);
    vec3 leave = max(a, b);
    float t = max(max(enter.x, enter.z), max(enter.y, 0.0));
    float end = min(min(leave.x, leave.z), min(leave.y, far));
    if (t >= end)
    {
        return h;
    }
    bool _805 = t > 0.0;
    bool _812;
    if (_805)
    {
        _812 = t > enter.y;
    }
    else
    {
        _812 = _805;
    }
    if (_812)
    {
        vec3 p = from + (dir * (t + 9.9999997473787516355514526367188e-05));
        ivec2 param = ivec2(floor(p.xz));
        vec2 g = heights(param);
        if (p.y < g.x)
        {
            h.found = true;
            h.t = t;
            ivec2 param_1 = ivec2(floor(p.xz));
            h.cell = inside(param_1);
            h.edge = true;
            vec3 _854;
            if (enter.x > enter.z)
            {
                _854 = vec3(-sign(dir.x), 0.0, 0.0);
            }
            else
            {
                _854 = vec3(0.0, 0.0, -sign(dir.z));
            }
            h.way = _854;
            return h;
        }
    }
    vec3 last = vec3(0.0, 1.0, 0.0);
    vec3 _957;
    float _1151;
    vec3 _1210;
    for (int i = 0; (i < most) && (t < end); i++)
    {
        vec3 p_1 = from + (dir * (t + 9.9999997473787516355514526367188e-05));
        ivec2 param_2 = ivec2(floor(p_1.xz));
        ivec2 c = inside(param_2);
        ivec2 sq = c / ivec2(16);
        vec2 far_side = (vec2(sq) + step(vec2(0.0), dir.xz)) * 16.0;
        vec2 to_side = (far_side - from.xz) / safe.xz;
        float past = min(min(to_side.x, to_side.y), end);
        float least = min(p_1.y, from.y + (dir.y * past));
        ivec2 param_3 = c;
        if (least > highest(param_3))
        {
            t = max(past, t + 0.001000000047497451305389404296875);
            if (to_side.x < to_side.y)
            {
                _957 = vec3(-sign(dir.x), 0.0, 0.0);
            }
            else
            {
                _957 = vec3(0.0, 0.0, -sign(dir.z));
            }
            last = _957;
            continue;
        }
        vec2 next = ((vec2(c) + step(vec2(0.0), dir.xz)) - from.xz) / safe.xz;
        float t1 = min(min(next.x, next.y), end);
        vec3 q = from + (dir * t1);
        ivec2 param_4 = c;
        vec2 now = heights(param_4);
        if (now.y > 0.0)
        {
            float top = now.x + now.y;
            ivec2 param_5 = c;
            float param_6 = top;
            vec2 slope = top_slope(param_5, param_6);
            vec2 param_7 = p_1.xz;
            ivec2 param_8 = c;
            float param_9 = top;
            vec2 param_10 = slope;
            float over0 = p_1.y - top_at(param_7, param_8, param_9, param_10);
            vec2 param_11 = q.xz;
            ivec2 param_12 = c;
            float param_13 = top;
            vec2 param_14 = slope;
            float over1 = q.y - top_at(param_11, param_12, param_13, param_14);
            bool _1054 = (over0 <= 0.0) && (over0 > (-0.449999988079071044921875));
            bool _1060;
            if (_1054)
            {
                _1060 = last.y == 0.0;
            }
            else
            {
                _1060 = _1054;
            }
            if (_1060)
            {
                h.found = true;
                h.t = t;
                h.cell = c;
                h.way = normalize(vec3(-slope.x, push.world.z, -slope.y));
                return h;
            }
            if (over0 <= 0.0)
            {
                h.found = true;
                h.t = t;
                h.cell = c;
                h.way = last;
                h.wall = true;
                return h;
            }
            if (over1 <= 0.0)
            {
                h.found = true;
                h.t = mix(t, t1, over0 / (over0 - over1));
                h.cell = c;
                h.way = normalize(vec3(-slope.x, push.world.z, -slope.y));
                return h;
            }
        }
        else
        {
            vec2 param_15 = p_1.xz;
            float over0_1 = p_1.y - ground_at(param_15);
            vec2 param_16 = q.xz;
            float over1_1 = q.y - ground_at(param_16);
            if ((over0_1 <= 0.0) || (over1_1 <= 0.0))
            {
                h.found = true;
                if (over0_1 <= 0.0)
                {
                    _1151 = t;
                }
                else
                {
                    _1151 = mix(t, t1, over0_1 / (over0_1 - over1_1));
                }
                h.t = _1151;
                h.cell = c;
                vec2 at = (from + (dir * h.t)).xz;
                vec2 param_17 = at - vec2(1.0, 0.0);
                vec2 param_18 = at + vec2(1.0, 0.0);
                vec2 param_19 = at - vec2(0.0, 1.0);
                vec2 param_20 = at + vec2(0.0, 1.0);
                h.way = normalize(vec3(ground_at(param_17) - ground_at(param_18), 2.0 * push.world.z, ground_at(param_19) - ground_at(param_20)));
                return h;
            }
        }
        if (next.x < next.y)
        {
            _1210 = vec3(-sign(dir.x), 0.0, 0.0);
        }
        else
        {
            _1210 = vec3(0.0, 0.0, -sign(dir.z));
        }
        last = _1210;
        t = max(t1, t + 9.9999997473787516355514526367188e-05);
    }
    return h;
}

float hash(vec2 p)
{
    vec3 q = fract(p.xyx * 0.103100001811981201171875);
    q += vec3(dot(q, q.yzx + vec3(33.3300018310546875)));
    return fract((q.x + q.y) * q.z);
}

float _noise(vec2 p)
{
    vec2 i = floor(p);
    vec2 f = p - i;
    f = (f * f) * (vec2(3.0) - (f * 2.0));
    vec2 param = i;
    vec2 param_1 = i + vec2(1.0, 0.0);
    vec2 param_2 = i + vec2(0.0, 1.0);
    vec2 param_3 = i + vec2(1.0);
    return mix(mix(hash(param), hash(param_1), f.x), mix(hash(param_2), hash(param_3), f.x), f.y);
}

int kind_of(ivec2 c)
{
    ivec2 param = c;
    return 255 - int((texelFetch(tex, inside(param), 0).w * 255.0) + 0.5);
}

vec3 color_of(ivec2 c)
{
    ivec2 param = c;
    return pow(texelFetch(tex, inside(param), 0).xyz, vec3(2.2000000476837158203125));
}

vec4 paving_at(vec2 p, float y)
{
    ivec2 c = ivec2(floor(p));
    vec4 of[9];
    vec4 _270;
    float near[9];
    float _297;
    for (int k = 0; k < 9; k++)
    {
        ivec2 at = (c + ivec2(k % 3, k / 3)) - ivec2(1);
        vec2 off = (vec2(at) + vec2(0.5)) - p;
        ivec2 param = at;
        int kind = kind_of(param);
        ivec2 param_1 = at;
        vec2 h = heights(param_1);
        bool _247 = kind == 2;
        bool _260;
        if (_247)
        {
            _260 = abs((h.x + h.y) - y) < 1.2000000476837158203125;
        }
        else
        {
            _260 = _247;
        }
        bool level = _260;
        if ((kind == 1) || level)
        {
            ivec2 param_2 = at;
            _270 = vec4(color_of(param_2), 1.0);
        }
        else
        {
            _270 = vec4(0.0);
        }
        of[k] = _270;
        if (((kind == 1) || (kind == 0)) || level)
        {
            _297 = exp((-1.10000002384185791015625) * dot(off, off));
        }
        else
        {
            _297 = 0.0;
        }
        near[k] = _297;
    }
    vec4 sum = vec4(0.0);
    float _all = 9.9999996826552253889678874634872e-21;
    for (int k_1 = 0; k_1 < 9; k_1++)
    {
        float like = 0.0;
        for (int j = 0; j < 9; j++)
        {
            vec4 d = of[j] - of[k_1];
            like += (near[j] * exp((-60.0) * dot(d, d)));
        }
        float w = near[k_1] * pow(like, 14.0);
        sum += (of[k_1] * w);
        _all += w;
    }
    return sum / vec4(_all);
}

vec3 made_of(Hit h, vec3 p, float wide, inout vec3 glows)
{
    vec2 at = (p.xz * push.world.z) + push.world.xy;
    if (h.edge)
    {
        ivec2 param = h.cell;
        float deep = heights(param).x - p.y;
        vec2 param_1 = vec2(p.y * 0.3499999940395355224609375, (at.x + at.y) * 0.0199999995529651641845703125);
        vec2 param_2 = vec2(p.y * 1.60000002384185791015625, 3.0);
        float band = (_noise(param_1) * 0.60000002384185791015625) + (_noise(param_2) * 0.4000000059604644775390625);
        vec3 earth = mix(vec3(0.0500000007450580596923828125, 0.03599999845027923583984375, 0.026000000536441802978515625), vec3(0.12999999523162841796875, 0.0949999988079071044921875, 0.061999998986721038818359375), vec3(band));
        float rim = 1.0 - smoothstep(max(wide * 1.5, 0.800000011920928955078125), max(wide * 2.5, 1.60000002384185791015625), deep);
        glows += ((vec3(1.0, 0.7200000286102294921875, 0.2800000011920928955078125) * rim) * 0.5);
        return earth * (1.0 - (smoothstep(0.0, 65.0, deep) * 0.699999988079071044921875));
    }
    ivec2 param_3 = h.cell;
    int kind = kind_of(param_3);
    float night = push.sun.w;
    float turned = push.look.y;
    vec2 param_4 = at * 0.0500000007450580596923828125;
    float snow = smoothstep(push.look.x - 12.0, push.look.x + 25.0, p.y + ((_noise(param_4) - 0.5) * 24.0)) * smoothstep(0.449999988079071044921875, 0.75, h.way.y);
    vec3 c = vec3(0.0);
    vec4 paving = vec4(0.0);
    if ((kind == 1) || (kind == 0))
    {
        vec2 param_5 = p.xz;
        float param_6 = p.y;
        paving = paving_at(param_5, param_6);
        kind = int(paving.w > 0.5);
    }
    if (kind == 5)
    {
        c = vec3(0.01200000010430812835693359375, 0.07500000298023223876953125, 0.100000001490116119384765625);
        snow = 0.0;
    }
    else
    {
        if (kind == 2)
        {
            vec4 _1535;
            if (h.wall)
            {
                _1535 = vec4(0.0);
            }
            else
            {
                vec2 param_7 = p.xz;
                float param_8 = p.y;
                _1535 = paving_at(param_7, param_8);
            }
            paving = _1535;
            vec3 _1550;
            if (paving.w > 0.5)
            {
                _1550 = paving.xyz / vec3(paving.w);
            }
            else
            {
                ivec2 param_9 = h.cell;
                _1550 = color_of(param_9);
            }
            c = _1550;
            if (h.wall)
            {
                ivec2 param_10 = h.cell;
                float up = clamp((p.y - heights(param_10).x) / 9.0, 0.0, 1.0);
                c = mix(c, vec3(0.4000000059604644775390625, 0.3549999892711639404296875, 0.2949999868869781494140625), vec3(0.75)) * mix(0.800000011920928955078125, 1.0, up);
                glows += ((((vec3(1.0, 0.550000011920928955078125, 0.20000000298023223876953125) * night) * 0.300000011920928955078125) * (1.0 - up)) * (1.0 - up));
            }
        }
        else
        {
            if (kind == 3)
            {
                vec2 param_11 = vec2(h.cell / ivec2(3));
                c = mix(vec3(0.01200000010430812835693359375, 0.034000001847743988037109375, 0.01400000043213367462158203125), vec3(0.02999999932944774627685546875, 0.061999998986721038818359375, 0.02199999988079071044921875), vec3(hash(param_11)));
                snow *= 0.75;
            }
            else
            {
                if (kind == 4)
                {
                    vec2 param_12 = vec2(h.cell / ivec2(5));
                    float which = hash(param_12);
                    vec3 green = mix(vec3(0.0500000007450580596923828125, 0.100000001490116119384765625, 0.0199999995529651641845703125), vec3(0.07999999821186065673828125, 0.12999999523162841796875, 0.02999999932944774627685546875), vec3(which));
                    vec3 gold = mix(vec3(0.4199999868869781494140625, 0.17000000178813934326171875, 0.02999999932944774627685546875), vec3(0.3400000035762786865234375, 0.070000000298023223876953125, 0.02999999932944774627685546875), vec3(which));
                    c = mix(mix(green, gold, vec3(turned)), vec3(0.085000000894069671630859375, 0.06599999964237213134765625, 0.05200000107288360595703125), vec3(smoothstep(20.0, -20.0, push.look.x)));
                    snow *= 0.60000002384185791015625;
                }
                else
                {
                    if (kind == 1)
                    {
                        c = (paving.xyz / vec3(paving.w)) * 0.89999997615814208984375;
                        snow *= 0.3499999940395355224609375;
                    }
                    else
                    {
                        vec2 param_13 = at * 0.0199999995529651641845703125;
                        vec2 param_14 = at * 0.10999999940395355224609375;
                        float patches = (_noise(param_13) * 0.60000002384185791015625) + (_noise(param_14) * 0.4000000059604644775390625);
                        vec3 meadow = mix(vec3(0.04500000178813934326171875, 0.085000000894069671630859375, 0.02199999988079071044921875), vec3(0.100000001490116119384765625, 0.115000002086162567138671875, 0.039999999105930328369140625), vec3(patches));
                        meadow = mix(meadow, meadow * vec3(1.7000000476837158203125, 1.14999997615814208984375, 0.699999988079071044921875), vec3(turned * 0.60000002384185791015625));
                        vec2 param_15 = (at * 0.070000000298023223876953125) + vec2(p.y * 0.0500000007450580596923828125);
                        vec3 rock = mix(vec3(0.100000001490116119384765625, 0.0949999988079071044921875, 0.0900000035762786865234375), vec3(0.189999997615814208984375, 0.180000007152557373046875, 0.16500000655651092529296875), vec3(_noise(param_15)));
                        c = mix(rock, meadow, vec3(smoothstep(0.62000000476837158203125, 0.839999973773956298828125, h.way.y + ((patches - 0.5) * 0.1599999964237213134765625))));
                    }
                }
            }
        }
    }
    c = mix(c, vec3(0.4199999868869781494140625, 0.449999988079071044921875, 0.5), vec3(snow));
    bool _1763 = (kind == 0) || (kind == 1);
    bool _1770;
    if (_1763)
    {
        _1770 = h.way.y < 0.999499976634979248046875;
    }
    else
    {
        _1770 = _1763;
    }
    if (_1770)
    {
        float steep = length(h.way.xz) / max(h.way.y, 0.0500000007450580596923828125);
        float line = 0.0;
        for (int k = 0; k < 2; k++)
        {
            float every = (k == 0) ? 10.0 : 50.0;
            float off = (abs(fract((p.y / every) + 0.5) - 0.5) * every) / max(steep, 0.0199999995529651641845703125);
            line = max(line, ((k == 0) ? 0.1599999964237213134765625 : 0.4000000059604644775390625) * (1.0 - smoothstep(wide * 0.60000002384185791015625, wide * 1.7000000476837158203125, off)));
        }
        c = mix(c, vec3(0.550000011920928955078125, 0.3959999978542327880859375, 0.15399999916553497314453125), vec3(line * smoothstep(0.070000000298023223876953125, 0.20000000298023223876953125, steep)));
    }
    return c;
}

vec3 wall_way(ivec2 c, float y, vec3 stepped)
{
    vec2 sum = vec2(0.0);
    for (int j = -3; j <= 3; j++)
    {
        for (int i = -3; i <= 3; i++)
        {
            ivec2 param = c + ivec2(i, j);
            vec2 h = heights(param);
            bool _665 = h.y > 0.0;
            bool _675;
            if (_665)
            {
                _675 = (h.x + h.y) > y;
            }
            else
            {
                _675 = _665;
            }
            if (_675)
            {
                sum -= (vec2(float(i), float(j)) * exp((-0.180000007152557373046875) * float((i * i) + (j * j))));
            }
        }
    }
    float far = length(sum);
    if (far < 0.5)
    {
        return stepped;
    }
    return normalize((vec3(sum.x, 0.0, sum.y) / vec3(far)) + (stepped * 0.1500000059604644775390625));
}

float open_to_sky(vec3 p)
{
    float shut = 0.0;
    for (int k = 0; k < 8; k++)
    {
        float a = (float(k) * 0.785398185253143310546875) + 0.300000011920928955078125;
        float out_by = ((k % 2) == 0) ? 2.5 : 6.0;
        ivec2 param = ivec2(floor(p.xz + (vec2(cos(a), sin(a)) * out_by)));
        vec2 h = heights(param);
        shut += clamp((((h.x + h.y) - p.y) / (out_by * push.world.z)) * 0.60000002384185791015625, 0.0, 1.0);
    }
    return 1.0 - ((0.75 * shut) / 8.0);
}

vec4 seen(vec2 at, float tall)
{
    vec3 up = cross(push.right.xyz, push.forward.xyz);
    vec3 way = (push.forward.xyz + (push.right.xyz * ((at.x * push.eye.w) * push.right.w))) + (up * (at.y * push.eye.w));
    way = normalize(way);
    float cell = push.world.z;
    vec3 from = vec3((push.eye.x - push.world.x) / cell, push.eye.y, (push.eye.z - push.world.y) / cell);
    vec3 dir = vec3(way.x / cell, way.y, way.z / cell);
    vec3 param = from;
    vec3 param_1 = dir;
    float param_2 = 1000000.0;
    int param_3 = 700;
    Hit h = follow(param, param_1, param_2, param_3);
    if (!h.found)
    {
        return vec4(0.0);
    }
    vec3 p = from + (dir * h.t);
    float wide = (h.t * push.eye.w) * tall;
    vec3 glows = vec3(0.0);
    Hit param_4 = h;
    vec3 param_5 = p;
    float param_6 = wide;
    vec3 param_7 = glows;
    vec3 _1948 = made_of(param_4, param_5, param_6, param_7);
    glows = param_7;
    vec3 c = _1948;
    int _1953;
    if (h.edge)
    {
        _1953 = 0;
    }
    else
    {
        ivec2 param_8 = h.cell;
        _1953 = kind_of(param_8);
    }
    int kind = _1953;
    float night = push.sun.w;
    vec3 sun = normalize(push.sun.xyz);
    vec3 _1973;
    if (h.wall)
    {
        ivec2 param_9 = h.cell;
        float param_10 = p.y;
        vec3 param_11 = h.way;
        _1973 = wall_way(param_9, param_10, param_11);
    }
    else
    {
        _1973 = h.way;
    }
    vec3 way_out = _1973;
    bool _1991 = kind == 5;
    bool _1997;
    if (_1991)
    {
        _1997 = !h.edge;
    }
    else
    {
        _1997 = _1991;
    }
    if (_1997)
    {
        vec2 q = p.xz * cell;
        float t = push.world.w;
        vec2 param_12 = (q * 0.3499999940395355224609375) + vec2(t * 0.5, t * 0.20000000298023223876953125);
        vec2 param_13 = (q * 0.3499999940395355224609375) + vec2(7.0 - (t * 0.300000011920928955078125), t * 0.4000000059604644775390625);
        vec2 param_14 = (q * 0.3499999940395355224609375) + vec2(3.0, t * 0.5);
        vec2 param_15 = (q * 0.3499999940395355224609375) + vec2(t * 0.4000000059604644775390625, 9.0);
        vec2 ripple = vec2(_noise(param_12) - _noise(param_13), _noise(param_14) - _noise(param_15));
        way_out = normalize(vec3(ripple.x * 0.1599999964237213134765625, 1.0, ripple.y * 0.1599999964237213134765625));
    }
    float faces = max(dot(way_out, sun), 0.0);
    float lit = 0.0;
    if (faces > 0.0)
    {
        vec3 out_of = (p + (vec3(h.way.x / cell, h.way.y, h.way.z / cell) * 0.300000011920928955078125)) + vec3(0.0, h.wall ? 0.0500000007450580596923828125 : 0.300000011920928955078125, 0.0);
        vec3 param_16 = out_of;
        vec3 param_17 = vec3(sun.x / cell, sun.y, sun.z / cell);
        float param_18 = 1000000.0;
        int param_19 = 160;
        lit = follow(param_16, param_17, param_18, param_19).found ? 0.0 : 1.0;
    }
    float _2111;
    if (h.edge)
    {
        _2111 = 0.5;
    }
    else
    {
        vec3 param_20 = p + vec3(0.0, 0.20000000298023223876953125, 0.0);
        _2111 = open_to_sky(param_20);
    }
    float sky_seen = _2111;
    float low = 1.0 - smoothstep(0.0500000007450580596923828125, 0.5, sun.y);
    vec3 sunlight = mix(mix(vec3(3.099999904632568359375, 2.75, 2.2999999523162841796875), vec3(3.400000095367431640625, 1.89999997615814208984375, 0.949999988079071044921875), vec3(low)), vec3(0.2800000011920928955078125, 0.36000001430511474609375, 0.550000011920928955078125), vec3(night));
    vec3 skylight = mix(vec3(0.62000000476837158203125, 0.7799999713897705078125, 1.0), vec3(0.100000001490116119384765625, 0.12999999523162841796875, 0.2199999988079071044921875), vec3(night));
    vec3 light = (((sunlight * faces) * lit) + ((skylight * sky_seen) * (0.550000011920928955078125 + (0.449999988079071044921875 * way_out.y)))) + ((vec3(0.1599999964237213134765625, 0.12999999523162841796875, 0.100000001490116119384765625) * (1.0 - night)) * (1.0 - way_out.y));
    vec3 out_color = (c * light) + glows;
    bool _2182 = kind == 5;
    bool _2188;
    if (_2182)
    {
        _2188 = !h.edge;
    }
    else
    {
        _2188 = _2182;
    }
    if (_2188)
    {
        vec3 back = reflect(way, way_out);
        float grazing = 0.02999999932944774627685546875 + (0.9700000286102294921875 * pow(1.0 - max(dot(-way, way_out), 0.0), 5.0));
        out_color += ((skylight * (0.3499999940395355224609375 + (0.64999997615814208984375 * grazing))) * 0.300000011920928955078125);
        out_color += (((sunlight * lit) * pow(max(dot(back, sun), 0.0), 220.0)) * 0.60000002384185791015625);
    }
    out_color *= 1.2000000476837158203125;
    out_color = (out_color * (vec3(1.0) + (out_color * 0.0500000007450580596923828125))) / (vec3(1.0) + (out_color * 0.949999988079071044921875));
    return vec4(pow(clamp(out_color, vec3(0.0), vec3(1.0)), vec3(0.4545454680919647216796875)), 1.0);
}

void main()
{
    size = ivec2(push.sizes.xy);
    vec2 a_pixel = vec2(abs(dFdx(v_at.x)), abs(dFdy(v_at.y)));
    float there = push.look.z;
    if (push.forward.w > 0.5)
    {
        float out_by = length(v_at);
        there *= (1.0 - smoothstep(1.0 - (2.0 * a_pixel.y), 1.0, out_by));
        if (out_by > 1.0)
        {
            discard;
        }
    }
    int side = max(int(push.look.w), 1);
    vec4 sum = vec4(0.0);
    for (int y = 0; y < side; y++)
    {
        for (int x = 0; x < side; x++)
        {
            vec2 off = ((vec2(float(x), float(y)) + vec2(0.5)) / vec2(float(side))) - vec2(0.5);
            vec2 param = v_at + (off * a_pixel);
            float param_1 = a_pixel.y;
            vec4 s = seen(param, param_1);
            sum += vec4(s.xyz * s.w, s.w);
        }
    }
    if (sum.w <= 0.0)
    {
        discard;
    }
    frag = vec4(sum.xyz / vec3(sum.w), (sum.w / float(side * side)) * there);
}

