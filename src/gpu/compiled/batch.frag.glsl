#version 330

uniform sampler2D tex;

layout(location = 0) out vec4 frag;
in vec2 v_uv;
in vec4 v_color;

void main()
{
    frag = texture(tex, v_uv) * v_color;
}

