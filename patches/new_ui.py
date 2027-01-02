"""New game grid (written for New 3DS Emu) and an in-game Quick Settings menu
(idea from Citra MMJ, code written new). Run from the Azahar source root."""
import pathlib

APP = "src/android/app/src/main/"


def replace(path, old, new):
    p = pathlib.Path(path)
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (path, old, s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")


def text_view(view_id, style, extra=""):
    return f"""
        <TextView
            android:id="@+id/{view_id}"
            style="@style/TextAppearance.Material3.{style}"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="center"
            android:singleLine="true"
            android:marqueeRepeatLimit="marquee_forever"
            android:ellipsize="none"
            android:requiresFadingEdge="horizontal"{extra}
            app:layout_constraintStart_toStartOf="parent"
            app:layout_constraintEnd_toEndOf="parent"
"""


# Same view IDs as before, so GameAdapter works unchanged.
card = """<?xml version="1.0" encoding="utf-8"?>
<com.google.android.material.card.MaterialCardView
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    style="?attr/materialCardViewOutlinedStyle"
    android:id="@+id/card_game"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_margin="6dp"
    android:clickable="true"
    android:focusable="true"
    app:cardCornerRadius="18dp"
    app:strokeColor="#2F7BFF"
    app:strokeWidth="1.5dp">

    <androidx.constraintlayout.widget.ConstraintLayout
        android:id="@+id/card_contents"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:padding="10dp">

        <ImageView
            android:id="@+id/image_game_screen"
            android:layout_width="104dp"
            android:layout_height="104dp"
            app:layout_constraintStart_toStartOf="parent"
            app:layout_constraintEnd_toEndOf="parent"
            app:layout_constraintTop_toTopOf="parent" />

        <ImageView
            android:id="@+id/image_cartridge"
            android:layout_width="24dp"
            android:layout_height="24dp"
            android:src="@drawable/cartridge"
            app:layout_constraintEnd_toEndOf="parent"
            app:layout_constraintTop_toTopOf="parent" />
""" + text_view("text_game_title", "TitleSmall", '\n            android:layout_marginTop="8dp"') + """            app:layout_constraintTop_toBottomOf="@+id/image_game_screen" />
""" + text_view("text_company", "BodySmall") + """            app:layout_constraintTop_toBottomOf="@+id/text_game_title" />
""" + text_view("text_game_region", "BodySmall") + """            app:layout_constraintTop_toBottomOf="@+id/text_company" />

    </androidx.constraintlayout.widget.ConstraintLayout>

</com.google.android.material.card.MaterialCardView>
"""
pathlib.Path(APP + "res/layout/card_game.xml").write_text(card, encoding="utf-8")

for folder, old, new in (("values", 1, 2), ("values-w600dp", 2, 4)):
    replace(APP + f"res/{folder}/integers.xml",
            f'<integer name="game_grid_columns">{old}</integer>',
            f'<integer name="game_grid_columns">{new}</integer>')

replace(APP + "res/menu/menu_in_game.xml",
        '    <item\n        android:id="@+id/menu_settings"',
        '    <item\n        android:id="@+id/menu_quick_settings"\n'
        '        android:icon="@drawable/ic_settings"\n'
        '        android:title="@string/quick_settings" />\n\n'
        '    <item\n        android:id="@+id/menu_settings"')

replace(APP + "res/values/strings.xml",
        '    <string name="game_controlled">Game Controlled</string>\n',
        '    <string name="game_controlled">Game Controlled</string>\n'
        '    <string name="quick_settings">Quick Settings</string>\n'
        '    <string name="quick_resolution">Internal Resolution</string>\n')

FRAGMENT = APP + "java/org/citra/citra_emu/fragments/EmulationFragment.kt"
replace(FRAGMENT,
        "                R.id.menu_settings -> {\n",
        "                R.id.menu_quick_settings -> {\n"
        "                    showQuickSettings()\n"
        "                    true\n"
        "                }\n\n"
        "                R.id.menu_settings -> {\n")
replace(FRAGMENT,
        "    fun updateShowPerformanceOverlay() {\n",
        """    private fun showQuickSettings() {
        val titles = arrayOf(
            getString(R.string.quick_resolution),
            getString(R.string.texture_sampling_name)
        )
        MaterialAlertDialogBuilder(requireContext())
            .setTitle(R.string.quick_settings)
            .setItems(titles) { _, which ->
                if (which == 0) {
                    showQuickChoice(
                        R.string.quick_resolution,
                        IntSetting.RESOLUTION_FACTOR,
                        R.array.resolutionFactorNames,
                        R.array.resolutionFactorValues
                    )
                } else {
                    showQuickChoice(
                        R.string.texture_sampling_name,
                        IntSetting.TEXTURE_SAMPLING,
                        R.array.textureSamplingNames,
                        R.array.textureSamplingValues
                    )
                }
            }
            .show()
    }

    private fun showQuickChoice(titleId: Int, setting: IntSetting, namesId: Int, valuesId: Int) {
        val values = resources.getIntArray(valuesId)
        val current = values.indexOf(activeSettings.get(setting))
        MaterialAlertDialogBuilder(requireContext())
            .setTitle(titleId)
            .setSingleChoiceItems(namesId, current) { dialog, index ->
                activeSettings.setByCurrentState(setting, values[index])
                SettingsFile.saveSetting(setting, activeSettings)
                NativeLibrary.reloadSettings()
                dialog.dismiss()
            }
            .show()
    }

    fun updateShowPerformanceOverlay() {
""")
