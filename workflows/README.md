# ComfyUI workflows

Export a workflow from ComfyUI with **Save (API Format)** and put it here, e.g.
`video.json` / `image.json`. Then set:

```
COMFYUI_URL=http://host.docker.internal:8188
COMFYUI_VIDEO_WORKFLOW=/workflows/video.json
COMFYUI_IMAGE_WORKFLOW=/workflows/image.json
```

Inside the JSON, use placeholders in string fields; the worker fills them per shot:
`{{prompt}}` `{{negative}}` `{{seed}}` `{{seconds}}` `{{width}}` `{{height}}` `{{image}}`.
A field whose whole value is a placeholder (e.g. `"seed": "{{seed}}"`) is replaced with the
number itself.
