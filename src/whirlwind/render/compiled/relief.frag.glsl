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
    float _327;
    float _336;
    for (int k = 0; k < 2; k++)
    {
        bvec2 _271 = bvec2(k == 0);
        ivec2 way = ivec2(_271.x ? ivec2(1, 0).x : ivec2(0, 1).x, _271.y ? ivec2(1, 0).y : ivec2(0, 1).y);
        ivec2 param = c + way;
        vec2 a = heights(param);
        ivec2 param_1 = c - way;
        vec2 b = heights(param_1);
        float up = (a.x + a.y) - top;
        float down = (top - b.x) - b.y;
        bool _305 = a.y > 0.0;
        bool _312;
        if (_305)
        {
            _312 = abs(up) < 2.599999904632568359375;
        }
        else
        {
            _312 = _305;
        }
        bool ahead = _312;
        bool _316 = b.y > 0.0;
        bool _322;
        if (_316)
        {
            _322 = abs(down) < 2.599999904632568359375;
        }
        else
        {
            _322 = _316;
        }
        bool behind = _322;
        if (ahead && behind)
        {
            _327 = (up + down) * 0.5;
        }
        else
        {
            if (ahead)
            {
                _336 = up;
            }
            else
            {
                _336 = behind ? down : 0.0;
            }
            _327 = _336;
        }
        s[k] = _327;
    }
    return s;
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
    bvec3 _365 = lessThan(abs(dir), vec3(9.9999999747524270787835121154785e-07));
    vec3 safe = vec3(_365.x ? vec3(9.9999999747524270787835121154785e-07).x : dir.x, _365.y ? vec3(9.9999999747524270787835121154785e-07).y : dir.y, _365.z ? vec3(9.9999999747524270787835121154785e-07).z : dir.z);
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
    bool _433 = t > 0.0;
    bool _440;
    if (_433)
    {
        _440 = t > enter.y;
    }
    else
    {
        _440 = _433;
    }
    if (_440)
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
            vec3 _483;
            if (enter.x > enter.z)
            {
                _483 = vec3(-sign(dir.x), 0.0, 0.0);
            }
            else
            {
                _483 = vec3(0.0, 0.0, -sign(dir.z));
            }
            h.way = _483;
            return h;
        }
    }
    vec3 last = vec3(0.0, 1.0, 0.0);
    vec3 _586;
    float _750;
    vec3 _809;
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
                _586 = vec3(-sign(dir.x), 0.0, 0.0);
            }
            else
            {
                _586 = vec3(0.0, 0.0, -sign(dir.z));
            }
            last = _586;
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
            vec2 mid = vec2(c) + vec2(0.5);
            float over0 = p_1.y - (top + dot(slope, p_1.xz - mid));
            float over1 = q.y - (top + dot(slope, q.xz - mid));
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
            vec2 param_7 = p_1.xz;
            float over0_1 = p_1.y - ground_at(param_7);
            vec2 param_8 = q.xz;
            float over1_1 = q.y - ground_at(param_8);
            if ((over0_1 <= 0.0) || (over1_1 <= 0.0))
            {
                h.found = true;
                if (over0_1 <= 0.0)
                {
                    _750 = t;
                }
                else
                {
                    _750 = mix(t, t1, over0_1 / (over0_1 - over1_1));
                }
                h.t = _750;
                h.cell = c;
                vec2 at = (from + (dir * h.t)).xz;
                vec2 param_9 = at - vec2(1.0, 0.0);
                vec2 param_10 = at + vec2(1.0, 0.0);
                vec2 param_11 = at - vec2(0.0, 1.0);
                vec2 param_12 = at + vec2(0.0, 1.0);
                h.way = normalize(vec3(ground_at(param_9) - ground_at(param_10), 2.0 * push.world.z, ground_at(param_11) - ground_at(param_12)));
                return h;
            }
        }
        if (next.x < next.y)
        {
            _809 = vec3(-sign(dir.x), 0.0, 0.0);
        }
        else
        {
            _809 = vec3(0.0, 0.0, -sign(dir.z));
        }
        last = _809;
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
    if (kind == 5)
    {
        c = vec3(0.01200000010430812835693359375, 0.07500000298023223876953125, 0.100000001490116119384765625);
        snow = 0.0;
    }
    else
    {
        if (kind == 2)
        {
            ivec2 param_5 = h.cell;
            c = color_of(param_5);
            if (h.wall)
            {
                vec2 house = floor(at / vec2(9.0));
                vec2 param_6 = house;
                c = mix(c, mix(vec3(0.4199999868869781494140625, 0.3400000035762786865234375, 0.25), vec3(0.3400000035762786865234375, 0.3300000131130218505859375, 0.3300000131130218505859375), vec3(hash(param_6))), vec3(0.64999997615814208984375));
                float _1147;
                if (abs(h.way.x) > 0.5)
                {
                    _1147 = at.y;
                }
                else
                {
                    _1147 = at.x;
                }
                float along = _1147;
                ivec2 param_7 = h.cell;
                float up = p.y - heights(param_7).x;
                vec2 pane = vec2(along / 2.400000095367431640625, up / 3.099999904632568359375);
                vec2 in_pane = fract(pane);
                float window = ((step(0.300000011920928955078125, in_pane.x) * step(in_pane.x, 0.7200000286102294921875)) * step(0.319999992847442626953125, in_pane.y)) * step(in_pane.y, 0.800000011920928955078125);
                window *= (1.0 - smoothstep(0.60000002384185791015625, 1.60000002384185791015625, wide));
                vec2 param_8 = floor(pane) + (house * 7.0);
                float lit = step(0.449999988079071044921875, hash(param_8));
                c = mix(c, vec3(0.0199999995529651641845703125, 0.02500000037252902984619140625, 0.02999999932944774627685546875), vec3(window * 0.800000011920928955078125));
                glows += ((((vec3(1.0, 0.579999983310699462890625, 0.20000000298023223876953125) * window) * lit) * night) * 1.60000002384185791015625);
                glows += (((vec3(1.0, 0.550000011920928955078125, 0.20000000298023223876953125) * smoothstep(0.60000002384185791015625, 1.60000002384185791015625, wide)) * night) * 0.119999997317790985107421875);
            }
        }
        else
        {
            if (kind == 3)
            {
                vec2 param_9 = vec2(h.cell / ivec2(3));
                c = mix(vec3(0.01200000010430812835693359375, 0.034000001847743988037109375, 0.01400000043213367462158203125), vec3(0.02999999932944774627685546875, 0.061999998986721038818359375, 0.02199999988079071044921875), vec3(hash(param_9)));
                snow *= 0.75;
            }
            else
            {
                if (kind == 4)
                {
                    vec2 param_10 = vec2(h.cell / ivec2(5));
                    float which = hash(param_10);
                    vec3 green = mix(vec3(0.0500000007450580596923828125, 0.100000001490116119384765625, 0.0199999995529651641845703125), vec3(0.07999999821186065673828125, 0.12999999523162841796875, 0.02999999932944774627685546875), vec3(which));
                    vec3 gold = mix(vec3(0.4199999868869781494140625, 0.17000000178813934326171875, 0.02999999932944774627685546875), vec3(0.3400000035762786865234375, 0.070000000298023223876953125, 0.02999999932944774627685546875), vec3(which));
                    c = mix(mix(green, gold, vec3(turned)), vec3(0.085000000894069671630859375, 0.06599999964237213134765625, 0.05200000107288360595703125), vec3(smoothstep(20.0, -20.0, push.look.x)));
                    snow *= 0.60000002384185791015625;
                }
                else
                {
                    if (kind == 1)
                    {
                        ivec2 param_11 = h.cell;
                        c = color_of(param_11) * 0.89999997615814208984375;
                        snow *= 0.3499999940395355224609375;
                    }
                    else
                    {
                        vec2 param_12 = at * 0.0199999995529651641845703125;
                        vec2 param_13 = at * 0.10999999940395355224609375;
                        float patches = (_noise(param_12) * 0.60000002384185791015625) + (_noise(param_13) * 0.4000000059604644775390625);
                        vec3 meadow = mix(vec3(0.04500000178813934326171875, 0.085000000894069671630859375, 0.02199999988079071044921875), vec3(0.100000001490116119384765625, 0.115000002086162567138671875, 0.039999999105930328369140625), vec3(patches));
                        meadow = mix(meadow, meadow * vec3(1.7000000476837158203125, 1.14999997615814208984375, 0.699999988079071044921875), vec3(turned * 0.60000002384185791015625));
                        vec2 param_14 = (at * 0.070000000298023223876953125) + vec2(p.y * 0.0500000007450580596923828125);
                        vec3 rock = mix(vec3(0.100000001490116119384765625, 0.0949999988079071044921875, 0.0900000035762786865234375), vec3(0.189999997615814208984375, 0.180000007152557373046875, 0.16500000655651092529296875), vec3(_noise(param_14)));
                        c = mix(rock, meadow, vec3(smoothstep(0.62000000476837158203125, 0.839999973773956298828125, h.way.y + ((patches - 0.5) * 0.1599999964237213134765625))));
                    }
                }
            }
        }
    }
    c = mix(c, vec3(0.4199999868869781494140625, 0.449999988079071044921875, 0.5), vec3(snow));
    bool _1393 = (kind == 0) || (kind == 1);
    bool _1400;
    if (_1393)
    {
        _1400 = h.way.y < 0.999499976634979248046875;
    }
    else
    {
        _1400 = _1393;
    }
    if (_1400)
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
    vec3 _1579 = made_of(param_4, param_5, param_6, param_7);
    glows = param_7;
    vec3 c = _1579;
    int _1584;
    if (h.edge)
    {
        _1584 = 0;
    }
    else
    {
        ivec2 param_8 = h.cell;
        _1584 = kind_of(param_8);
    }
    int kind = _1584;
    float night = push.sun.w;
    vec3 sun = normalize(push.sun.xyz);
    vec3 way_out = h.way;
    bool _1605 = kind == 5;
    bool _1611;
    if (_1605)
    {
        _1611 = !h.edge;
    }
    else
    {
        _1611 = _1605;
    }
    if (_1611)
    {
        vec2 q = p.xz * cell;
        float t = push.world.w;
        vec2 param_9 = (q * 0.3499999940395355224609375) + vec2(t * 0.5, t * 0.20000000298023223876953125);
        vec2 param_10 = (q * 0.3499999940395355224609375) + vec2(7.0 - (t * 0.300000011920928955078125), t * 0.4000000059604644775390625);
        vec2 param_11 = (q * 0.3499999940395355224609375) + vec2(3.0, t * 0.5);
        vec2 param_12 = (q * 0.3499999940395355224609375) + vec2(t * 0.4000000059604644775390625, 9.0);
        vec2 ripple = vec2(_noise(param_9) - _noise(param_10), _noise(param_11) - _noise(param_12));
        way_out = normalize(vec3(ripple.x * 0.2800000011920928955078125, 1.0, ripple.y * 0.2800000011920928955078125));
    }
    float faces = max(dot(way_out, sun), 0.0);
    float lit = 0.0;
    if (faces > 0.0)
    {
        vec3 out_of = (p + (vec3(h.way.x / cell, h.way.y, h.way.z / cell) * 0.119999997317790985107421875)) + vec3(0.0, 0.0500000007450580596923828125, 0.0);
        vec3 param_13 = out_of;
        vec3 param_14 = vec3(sun.x / cell, sun.y, sun.z / cell);
        float param_15 = 1000000.0;
        int param_16 = 160;
        lit = follow(param_13, param_14, param_15, param_16).found ? 0.0 : 1.0;
    }
    float _1721;
    if (h.edge)
    {
        _1721 = 0.5;
    }
    else
    {
        vec3 param_17 = p + vec3(0.0, 0.20000000298023223876953125, 0.0);
        _1721 = open_to_sky(param_17);
    }
    float sky_seen = _1721;
    float low = 1.0 - smoothstep(0.0500000007450580596923828125, 0.5, sun.y);
    vec3 sunlight = mix(mix(vec3(3.099999904632568359375, 2.75, 2.2999999523162841796875), vec3(3.400000095367431640625, 1.89999997615814208984375, 0.949999988079071044921875), vec3(low)), vec3(0.2800000011920928955078125, 0.36000001430511474609375, 0.550000011920928955078125), vec3(night));
    vec3 skylight = mix(vec3(0.62000000476837158203125, 0.7799999713897705078125, 1.0), vec3(0.100000001490116119384765625, 0.12999999523162841796875, 0.2199999988079071044921875), vec3(night));
    vec3 light = (((sunlight * faces) * lit) + ((skylight * sky_seen) * (0.550000011920928955078125 + (0.449999988079071044921875 * way_out.y)))) + ((vec3(0.1599999964237213134765625, 0.12999999523162841796875, 0.100000001490116119384765625) * (1.0 - night)) * (1.0 - way_out.y));
    vec3 out_color = (c * light) + glows;
    bool _1791 = kind == 5;
    bool _1797;
    if (_1791)
    {
        _1797 = !h.edge;
    }
    else
    {
        _1797 = _1791;
    }
    if (_1797)
    {
        vec3 back = reflect(way, way_out);
        float grazing = 0.02999999932944774627685546875 + (0.9700000286102294921875 * pow(1.0 - max(dot(-way, way_out), 0.0), 5.0));
        out_color += ((skylight * (0.3499999940395355224609375 + (0.64999997615814208984375 * grazing))) * 0.300000011920928955078125);
        out_color += (((sunlight * lit) * pow(max(dot(back, sun), 0.0), 90.0)) * 1.39999997615814208984375);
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

