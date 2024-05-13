#version 330 core

out vec4 FragColor;
in vec2 uvs;

uniform sampler2D surface;
uniform sampler2D overlay;
uniform sampler2D floor_surf;
uniform sampler2D shiny_shader_surf;

uniform vec2 offset;
uniform int time;
uniform vec2 res = vec2(960.0,540.0);
uniform int s; // shader
uniform float mapsize;

uniform vec4 rgb;

float sun_limit = .3;

uniform int lights_num;
uniform vec4 lights[128];

uniform int shades_num;
uniform float shades_w;
uniform vec4 shades[128];
uniform int shades_x[128];
uniform sampler2D shades_img;

// Transition
uniform int pixel_size;
uniform float transition;
uniform int   trans_open;
const int trans_inc = 10;
const vec4 gray = vec4(107.0/255.0, 97.0/255.0, 94.0/255.0, 1.0);
float rand(vec2 co){
    return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
}

void main() {
    vec2 pos = uvs*res+offset;
    vec2 fragpos = (vec2(0.0,1.0)-uvs)*res;
    vec4 floor_color = texture2D(floor_surf, uvs);
    vec4 world_color = texture2D(surface, uvs);
    vec4 overlay_color = texture2D(overlay, uvs);
    bool do_world = world_color.rgb != vec3(0.0,0.0,0.0);

    // DAYNIGHT CYCLE (S=1)
    float timeOfDay = 1.0;
    if (s >= 1) {
        timeOfDay = abs(sin(time*(2*3.14)/60000.0));
        vec3 dayColor = vec3(0.5, 0.5, 0.5); // Bleu clair pour le jour
        vec3 nightColor = vec3(0.1, 0.1, 0.3); // Bleu foncé pour la nuit
        vec3 sunColor = vec3(0.5, 0.1, 0.3); // Bleu foncé pour la nuit
        vec3 color;
        if (timeOfDay<sun_limit) {
            color = mix(nightColor, sunColor, timeOfDay/sun_limit);}
        else {
            color = mix(sunColor, dayColor, (timeOfDay-sun_limit)/(1.0-sun_limit));}
        world_color.rgb = mix(world_color.rgb, color, 0.2);
        floor_color.rgb = mix(floor_color.rgb, color, 0.5);
    }
     
    // Overlay / World / Floor
    FragColor = floor_color;
    if (overlay_color.a == 1.0 && transition==0) {
        FragColor = overlay_color; return;
    }

    if (do_world)
        FragColor = world_color;

    // SHADOWS (S=3)
    else if (s == 3) {
        for (int i = 0; i < shades_num; i++) {
            vec4 r = shades[i];
            int ix = shades_x[i];
            float w = r.z; float h = r.a;

            vec2 o = normalize(vec2(r.x+w/2,r.y+h));

            //pos.x = r.x + r.y+h - pos.y;
            //pos.y = r.x + r.y+h - pos.x;

            float y = pos.y - r.y;
            if (r.y+h > 0) y = 2*h - (pos.y - r.y);

            if (0 <= y && y < h) {
                float row = (h-1-y) / h;
                float x = pos.x - row * o.x * 64 - r.x;

                if (0 <= x && x < w && texture2D(shades_img, vec2((ix+x)/shades_w,y/128.0)).rgb != vec3(0,0,0)) {
                    FragColor.rgb *= (1 - timeOfDay);
                    break;
                }
            }
        }
    }

    // GRAYSCALE
    FragColor.rgb *= 1-pow(length(pos/mapsize),2)/2.0;

    // GLOW (S=1 ou 2)
    for (int i = 0; i < lights_num; i++) {
        vec4 l = lights[i];
        float d = distance(l.xy, pos);

        if (d <= l.a) {
            float c = 1.0 - (d / l.a);
            FragColor.rgb += c * vec3(1.0,1.0,1.0) * l.z * (1-timeOfDay);
        }
    }

    // SHINY SHADER
    float t = time*(2*3.14)/6000.0;
    if (texture2D(shiny_shader_surf, uvs).x == 1.0 && do_world) {
        FragColor.rgb += vec3(
            .1*sin(t+offset.x*(2*3.14)/256.0),
            .1*sin(t+offset.y*(2*3.14)/256.0),
            .1*sin(t));
    }

    // RGB
    FragColor.rgb *= rgb.rgb;
    if (rgb.a == 1) {
        FragColor.rgb = vec3(1,1,1) - FragColor.rgb;
    }

    // Focus
    float dx = 32.0 / res.x;
    float dy = 32.0 / res.y;
    vec2 Coord = vec2(dx * floor(uvs.x / dx),
                      dy * floor(uvs.y / dy));
    //FragColor.rgb *= min(1, .7 - distance(Coord, vec2(.5,.5)));

    // TRANSITION
    if (transition!=0) {
        float trans = floor(transition*trans_inc);
        float tf    = fract(transition*trans_inc);
        float random= rand(floor(uvs*res/pixel_size));

        if (random < tf) trans++;
        
        FragColor = mix(FragColor, gray, abs(trans_open-trans/trans_inc));
    }

    // PAUSE DEAD MENU
    if (overlay_color.a != 0.0 && transition==0)
        FragColor += overlay_color;
}
