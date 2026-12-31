#version 330

struct Push
{
    mat4 transform;
};

uniform Push push;

out vec3 v_color;
layout(location = 1) in vec3 color;
layout(location = 0) in vec2 pos;

void main()
{
    v_color = color;
    gl_Position = push.transform * vec4(pos, 0.0, 1.0);
}

