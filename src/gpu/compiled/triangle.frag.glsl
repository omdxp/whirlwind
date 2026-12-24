#version 330

layout(location = 0) out vec4 frag;
in vec3 v_color;

void main()
{
    frag = vec4(v_color, 1.0);
}

