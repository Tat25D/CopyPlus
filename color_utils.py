def resolve_button_color(word_data, active_index, total_active, theme_palette, default_color="#2C3E50"):
    if word_data.get("is_custom_color", False):
        return word_data.get("color", default_color)
    if theme_palette and isinstance(theme_palette, list) and len(theme_palette) > 0:
        if total_active > 1:
            min_bound = int(len(theme_palette) * 0.2)
            max_bound = int(len(theme_palette) * 0.8)
            scaled_index = min_bound + int((active_index / (total_active - 1)) * (max_bound - min_bound))
        else:
            scaled_index = len(theme_palette) // 2
        return str(theme_palette[scaled_index])
    return word_data.get("color", default_color)
