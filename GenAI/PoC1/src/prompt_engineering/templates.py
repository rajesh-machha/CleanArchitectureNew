import yaml

def load_prompt(template_name, **kwargs):
    with open("config/prompt_templates.yaml", "r") as f:
        templates = yaml.safe_load(f)
    template = templates[template_name]
    system = template["system"]
    user = template["user"].format(**kwargs)
    return system, user
