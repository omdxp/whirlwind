#version 330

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

out vec2 v_at;

void main()
{
    bool _16 = gl_VertexID == 1;
    bool _23;
    if (!_16)
    {
        _23 = gl_VertexID == 2;
    }
    else
    {
        _23 = _16;
    }
    bool _30;
    if (!_23)
    {
        _30 = gl_VertexID == 4;
    }
    else
    {
        _30 = _23;
    }
    bool _35 = gl_VertexID == 2;
    bool _41;
    if (!_35)
    {
        _41 = gl_VertexID == 4;
    }
    else
    {
        _41 = _35;
    }
    bool _48;
    if (!_41)
    {
        _48 = gl_VertexID == 5;
    }
    else
    {
        _48 = _41;
    }
    vec2 corner = vec2(float(_30), float(_48));
    v_at = (corner * 2.0) - vec2(1.0);
    gl_Position = vec4(mix(push.box.xy, push.box.zw, corner), 0.0, 1.0);
}

