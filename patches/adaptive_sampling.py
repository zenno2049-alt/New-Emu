"""Add an "Adaptive" texture sampling mode and make it the Android default.

Adaptive keeps the game's magnification filter (pixel art and UI stay sharp) and
uses linear filtering when textures are shrunk and between mipmap levels.
Game texture data is not changed. Run from the Azahar source root.
"""
import pathlib


def replace(path, old, new):
    p = pathlib.Path(path)
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (path, old, s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")


APP = "src/android/app/src/main/"

replace("src/common/settings.h",
        "    Linear = 2,\n};\n\nenum class AspectRatio",
        "    Linear = 2,\n    Adaptive = 3,\n};\n\nenum class AspectRatio")

replace("src/common/settings.cpp",
        "    case TextureSampling::GameControlled:\n",
        "    case TextureSampling::Adaptive:\n        return \"Adaptive\";\n"
        "    case TextureSampling::GameControlled:\n")

CACHE = "src/video_core/rasterizer_cache/rasterizer_cache.h"
replace(CACHE,
        ".min_filter = get_filter(config.min_filter),\n        .mip_filter = get_filter(config.mip_filter),",
        ".min_filter = adaptive ? TextureFilter::Linear : get_filter(config.min_filter),\n"
        "        .mip_filter = adaptive ? TextureFilter::Linear : get_filter(config.mip_filter),")
replace(CACHE,
        "    const SamplerParams params = {\n        .mag_filter = get_filter(config.mag_filter),",
        "    const bool adaptive =\n"
        "        Settings::values.texture_sampling.GetValue() == Settings::TextureSampling::Adaptive;\n\n"
        "    const SamplerParams params = {\n        .mag_filter = get_filter(config.mag_filter),")

replace(APP + "res/values/arrays.xml",
        "        <item>@string/game_controlled</item>\n        <item>@string/nearest_neighbor</item>\n"
        "        <item>@string/linear</item>\n",
        "        <item>@string/adaptive_sampling</item>\n        <item>@string/game_controlled</item>\n"
        "        <item>@string/nearest_neighbor</item>\n        <item>@string/linear</item>\n")
replace(APP + "res/values/arrays.xml",
        '<integer-array name="textureSamplingValues">\n        <item>0</item>',
        '<integer-array name="textureSamplingValues">\n        <item>3</item>\n        <item>0</item>')
replace(APP + "res/values/strings.xml",
        '    <string name="game_controlled">Game Controlled</string>\n',
        '    <string name="game_controlled">Game Controlled</string>\n'
        '    <string name="adaptive_sampling">Adaptive (New 3DS Emu)</string>\n')
replace(APP + "java/org/citra/citra_emu/features/settings/model/IntSetting.kt",
        "TEXTURE_SAMPLING(SettingKeys.texture_sampling(), CitraSettings.SECTION_RENDERER, 0),",
        "TEXTURE_SAMPLING(SettingKeys.texture_sampling(), CitraSettings.SECTION_RENDERER, 3),")
