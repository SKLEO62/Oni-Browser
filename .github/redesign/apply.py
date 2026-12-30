#!/usr/bin/env python3
"""Apply ONI Browser 3.9.0-alpha visual refresh to extracted Android sources."""
from pathlib import Path

ROOT = Path.cwd()
MAIN = ROOT / "app/src/main/java/com/oni/browser/MainActivity.kt"
s = MAIN.read_text(encoding="utf-8")


def replace_method(source: str, name: str, replacement: str) -> str:
    marker = f"    private fun {name}("
    start = source.find(marker)
    if start < 0:
        raise SystemExit(f"Could not find method {name}")
    end = source.find("\n    private fun ", start + len(marker))
    if end < 0:
        raise SystemExit(f"Could not find end of method {name}")
    return source[:start] + replacement.rstrip() + "\n" + source[end + 1:]


# Palette refresh: graphite base, quieter surfaces, focused crimson accent.
s = s.replace("private val bg = Color.rgb(17, 19, 24)", "private val bg = Color.rgb(11, 13, 18)")
s = s.replace("private val surface = Color.rgb(25, 28, 35)", "private val surface = Color.rgb(22, 25, 33)")
s = s.replace("private val surface2 = Color.rgb(36, 38, 48)", "private val surface2 = Color.rgb(30, 34, 43)")
s = s.replace("private val red = Color.rgb(198, 40, 69)", "private val red = Color.rgb(190, 28, 60)")
s = s.replace("private val redBright = Color.rgb(230, 75, 100)", "private val redBright = Color.rgb(239, 76, 110)")
s = s.replace("private val white = Color.rgb(231, 234, 240)", "private val white = Color.rgb(243, 244, 248)")
s = s.replace("private val muted = Color.rgb(174, 180, 192)", "private val muted = Color.rgb(163, 170, 183)")

s = replace_method(s, "buildShell", r'''    private fun buildShell() {
        root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(bg)
            setPadding(dp(10), dp(5), dp(10), dp(8))
        }
        content = FrameLayout(this)
        root.addView(content, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f))
        root.addView(buildBottomNav(), LinearLayout.LayoutParams(match(), dp(76)))
        setContentView(root)
    }''')

s = replace_method(s, "buildBottomNav", r'''    private fun buildBottomNav(): View {
        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            setPadding(dp(6), dp(6), dp(6), dp(6))
            background = rounded(0xFF151820.toInt(), dp(22), 0xFF34303A.toInt(), dp(1))
            elevation = dp(8).toFloat()
        }
        val active = tabs.getOrNull(activeTab).takeIf { screen == Screen.BROWSER }
        val items: List<Triple<Int, String, () -> Unit>> = if (active != null) {
            listOf(
                Triple(R.drawable.ic_back, "Назад") { if (active.canGoBack) active.session.goBack() else showHome() },
                Triple(R.drawable.ic_forward, "Вперёд") { active.session.goForward() },
                Triple(R.drawable.ic_home, "Домой") { showHome() },
                Triple(R.drawable.ic_tabs, "Вкладки") { showTabs() },
                Triple(R.drawable.ic_menu, "Меню") { showMenu() }
            )
        } else {
            listOf(
                Triple(R.drawable.ic_home, "Главная") { showHome() },
                Triple(R.drawable.ic_tabs, "Вкладки") { showTabs() },
                Triple(R.drawable.ic_ai, "ONI AI") { showAi() },
                Triple(R.drawable.ic_menu, "Меню") { showMenu() }
            )
        }
        items.forEach { (icon, label, action) ->
            val selected = if (active != null) label == "Домой" else when (label) {
                "Главная" -> screen == Screen.HOME
                "Вкладки" -> screen == Screen.TABS
                "ONI AI" -> screen == Screen.AI
                "Меню" -> screen == Screen.MENU
                else -> false
            }
            val item = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                minimumHeight = dp(60)
                setPadding(dp(3), dp(5), dp(3), dp(4))
                isClickable = true
                isFocusable = true
                background = if (selected) rounded(0xFF321620.toInt(), dp(16), 0xFF6D2940.toInt(), dp(1)) else null
                setOnClickListener { action() }
            }
            item.addView(ImageView(this).apply {
                setImageResource(icon)
                imageTintList = android.content.res.ColorStateList.valueOf(if (selected) redBright else 0xFFBEC3CE.toInt())
                contentDescription = label
                scaleType = ImageView.ScaleType.FIT_CENTER
            }, LinearLayout.LayoutParams(dp(23), dp(23)))
            item.addView(text(label, 9.5f, if (selected) redBright else muted, selected), marginParams(wrap(), wrap(), top = dp(4)))
            bar.addView(item, LinearLayout.LayoutParams(0, match(), 1f).apply {
                setMargins(dp(2), 0, dp(2), 0)
            })
        }
        return bar
    }''')

s = replace_method(s, "showHome", r'''    private fun showHome() {
        screen = Screen.HOME
        content.removeAllViews()
        val page = column(dp(10), dp(10)).apply { clipToPadding = false }

        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(2), dp(5), dp(2), dp(7))
        }
        header.addView(FrameLayout(this).apply {
            background = rounded(0xFF21151D.toInt(), dp(15), 0xFF663044.toInt(), dp(1))
            addView(ImageView(this@MainActivity).apply {
                setImageResource(R.drawable.ic_oni_mark)
                scaleType = ImageView.ScaleType.FIT_CENTER
                contentDescription = "Эмблема ONI Browser"
            }, FrameLayout.LayoutParams(dp(44), dp(44), Gravity.CENTER))
        }, LinearLayout.LayoutParams(dp(52), dp(52)))
        val brand = column(0, 0)
        brand.addView(text("ONI BROWSER", 20f, white, true))
        brand.addView(text("БЫСТРЫЙ  •  ПРИВАТНЫЙ  •  УМНЫЙ", 9f, muted, true), marginParams(wrap(), wrap(), top = dp(3)))
        header.addView(brand, LinearLayout.LayoutParams(0, wrap(), 1f).apply { leftMargin = dp(10) })
        val versionPill = TextView(this).apply {
            text = "${appVersionName()}"
            textSize = 9f
            setTextColor(redBright)
            gravity = Gravity.CENTER
            setPadding(dp(9), dp(7), dp(9), dp(7))
            background = rounded(0xFF28151E.toInt(), dp(20), 0xFF6A2B41.toInt(), dp(1))
        }
        header.addView(versionPill)
        header.addView(actionText("⋯", "Открыть меню") { showMenu() })
        page.addView(header)

        val hero = FrameLayout(this).apply {
            background = rounded(bg, dp(23), 0xFF693047.toInt(), dp(1))
            clipToOutline = true
            elevation = dp(3).toFloat()
        }
        val wallpaper = homeWallpaper ?: BitmapFactory.decodeResource(resources, R.drawable.oni_home_wallpaper).also { homeWallpaper = it }
        hero.addView(ImageView(this).apply {
            setImageBitmap(wallpaper)
            scaleType = ImageView.ScaleType.CENTER_CROP
            contentDescription = "Японский ночной пейзаж с красной луной и тории"
        }, FrameLayout.LayoutParams(match(), match()))
        hero.addView(View(this).apply {
            background = GradientDrawable(
                GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(0x11111318, 0x55111318, 0xF20B0D12.toInt())
            )
        }, FrameLayout.LayoutParams(match(), match()))
        val heroContent = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.BOTTOM
            setPadding(dp(19), dp(16), dp(19), dp(17))
        }
        val heroTag = TextView(this).apply {
            text = "ТВОЯ НОВАЯ ТОЧКА ВХОДА"
            textSize = 9f
            letterSpacing = 0.13f
            setTextColor(0xFFFFB5C4.toInt())
            typeface = Typeface.create("sans-serif-condensed", Typeface.BOLD)
            setPadding(dp(10), dp(6), dp(10), dp(6))
            background = rounded(0x88200E17.toInt(), dp(30), 0x66E64B64, dp(1))
        }
        heroContent.addView(heroTag, marginParams(wrap(), wrap(), bottom = dp(8)))
        heroContent.addView(text("ТВОЁ ПРОСТРАНСТВО", 24f, white, true))
        heroContent.addView(text("в интернете", 21f, 0xFFFFB8C6.toInt(), true), marginParams(wrap(), wrap(), top = dp(1)))
        heroContent.addView(text("Приватность, контроль и свобода выбора.", 11f, 0xFFE0DDE4.toInt()), marginParams(wrap(), wrap(), top = dp(7)))
        hero.addView(heroContent, FrameLayout.LayoutParams(match(), match()))
        page.addView(hero, marginParams(match(), dp(184), top = dp(2), bottom = dp(2)))

        val searchBox = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(13), dp(5), dp(5), dp(5))
            background = rounded(0xFF1C2029.toInt(), dp(19), 0xFF8A354F.toInt(), dp(1))
            minimumHeight = dp(60)
            elevation = dp(2).toFloat()
        }
        searchBox.addView(ImageView(this).apply {
            setImageResource(R.drawable.ic_search)
            imageTintList = android.content.res.ColorStateList.valueOf(redBright)
            contentDescription = "Поиск и адрес"
        }, LinearLayout.LayoutParams(dp(27), dp(27)))
        val address = EditText(this).apply {
            hint = "Введите запрос или адрес"
            setHintTextColor(muted)
            setTextColor(white)
            textSize = 14f
            setSingleLine(true)
            imeOptions = EditorInfo.IME_ACTION_GO
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI
            background = null
            setPadding(dp(9), dp(10), dp(4), dp(10))
            minHeight = dp(48)
            contentDescription = "Строка поиска и адреса"
            setOnEditorActionListener { _, actionId, _ ->
                if (actionId == EditorInfo.IME_ACTION_GO || actionId == EditorInfo.IME_ACTION_DONE) {
                    openFromInput(text.toString()); true
                } else false
            }
        }
        searchBox.addView(address, LinearLayout.LayoutParams(0, wrap(), 1f))
        searchBox.addView(FrameLayout(this).apply {
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(redBright, red)).apply { cornerRadius = dp(15).toFloat() }
            isClickable = true
            isFocusable = true
            contentDescription = "Перейти"
            setOnClickListener { openFromInput(address.text.toString()) }
            addView(TextView(this@MainActivity).apply { text = "→"; textSize = 24f; gravity = Gravity.CENTER; setTextColor(Color.WHITE) },
                FrameLayout.LayoutParams(dp(46), dp(46), Gravity.CENTER))
        }, LinearLayout.LayoutParams(dp(48), dp(48)))
        page.addView(searchBox, marginParams(match(), dp(60), top = dp(8)))

        val shortcutsHeader = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        shortcutsHeader.addView(sectionTitle("БЫСТРЫЙ ДОСТУП"), LinearLayout.LayoutParams(0, wrap(), 1f))
        shortcutsHeader.addView(text("${loadShortcuts().size}/18", 10f, muted, true))
        shortcutsHeader.addView(smallButton("＋") { showShortcutEditor() }.apply { minHeight = dp(38); minWidth = dp(42) },
            LinearLayout.LayoutParams(dp(42), dp(38)).apply { leftMargin = dp(8) })
        page.addView(shortcutsHeader, marginParams(match(), dp(40), top = dp(8), bottom = dp(2)))
        val shortcuts = loadShortcuts()
        val grid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val slots = shortcuts.size + if (shortcuts.size < 18) 1 else 0
        for (start in 0 until slots step 4) {
            val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            for (index in start until minOf(start + 4, slots)) {
                val tile = if (index < shortcuts.size) shortcutTile(shortcuts[index], index) else addShortcutTile()
                row.addView(tile, LinearLayout.LayoutParams(0, dp(98), 1f).apply { setMargins(dp(3), dp(3), dp(3), dp(3)) })
            }
            while (row.childCount < 4) row.addView(View(this), LinearLayout.LayoutParams(0, dp(98), 1f))
            grid.addView(row)
        }
        page.addView(grid)

        page.addView(sectionTitle("ИНСТРУМЕНТЫ"), marginParams(match(), wrap(), top = dp(12), bottom = dp(5)))
        val toolRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val toolItems = listOf(
            Triple(R.drawable.ic_bookmark, "Закладки", "Сохранённые сайты") to { showBookmarks() },
            Triple(R.drawable.ic_history, "История", "Недавние посещения") to { showHistory() },
            Triple(R.drawable.ic_download, "Загрузки", "Файлы браузера") to { showDownloads() }
        )
        toolItems.forEach { (item, action) ->
            val tile = toolInfoTile(item.first, item.second, item.third).apply {
                isClickable = true
                isFocusable = true
                setOnClickListener { action() }
            }
            toolRow.addView(tile, LinearLayout.LayoutParams(0, dp(103), 1f).apply { setMargins(dp(3), 0, dp(3), 0) })
        }
        page.addView(toolRow)

        page.addView(sectionTitle("ПРОДОЛЖИТЬ"), marginParams(match(), wrap(), top = dp(14), bottom = dp(5)))
        val active = tabs.getOrNull(activeTab)
        if (active != null) {
            val sessionCard = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(13), dp(12), dp(12), dp(12))
                background = rounded(surface, dp(17), 0xFF3A3944.toInt(), dp(1))
                isClickable = true
                isFocusable = true
                setOnClickListener { showBrowser() }
            }
            sessionCard.addView(FrameLayout(this).apply {
                background = rounded(0xFF291722.toInt(), dp(13), 0xFF6B2E46.toInt(), dp(1))
                addView(ImageView(this@MainActivity).apply { setImageResource(R.drawable.ic_tabs); imageTintList = android.content.res.ColorStateList.valueOf(redBright) },
                    FrameLayout.LayoutParams(dp(23), dp(23), Gravity.CENTER))
            }, LinearLayout.LayoutParams(dp(44), dp(44)))
            val detail = column(0, 2)
            detail.addView(text(active.title.ifBlank { "Активная вкладка" }, 13f, white, true))
            detail.addView(text(active.lastUrl.ifBlank { "Новая вкладка" }, 10f, muted))
            sessionCard.addView(detail, LinearLayout.LayoutParams(0, wrap(), 1f).apply { leftMargin = dp(10) })
            sessionCard.addView(text("↗", 20f, redBright, true))
            page.addView(sessionCard, marginParams(match(), wrap()))
        } else {
            page.addView(infoTile("◉", "Готово к работе", "Открой сайт через строку поиска"), marginParams(match(), dp(82)))
        }

        val aiTeaser = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(13), dp(12), dp(13), dp(12))
            background = rounded(0xFF21151D.toInt(), dp(18), 0xFF633047.toInt(), dp(1))
            isClickable = true
            isFocusable = true
            setOnClickListener { showAi() }
        }
        aiTeaser.addView(ImageView(this).apply { setImageResource(R.drawable.ic_ai); imageTintList = android.content.res.ColorStateList.valueOf(redBright) }, LinearLayout.LayoutParams(dp(31), dp(31)))
        val aiLabel = column(0, 2)
        aiLabel.addView(text("ONI AI", 14f, white, true))
        aiLabel.addView(text("Локальные и облачные модели", 10f, muted))
        aiTeaser.addView(aiLabel, LinearLayout.LayoutParams(0, wrap(), 1f).apply { leftMargin = dp(10) })
        aiTeaser.addView(text("Открыть  ›", 11f, redBright, true))
        page.addView(aiTeaser, marginParams(match(), wrap(), top = dp(10), bottom = dp(12)))
        content.addView(wrapScroll(page))
        refreshShellNav()
    }''')

s = replace_method(s, "shortcutTile", r'''    private fun shortcutTile(shortcut: Shortcut, index: Int): View {
        val label = shortcut.label
        val style = when {
            label.contains("youtube", true) -> "▶" to 0xFFFF0033.toInt()
            label.contains("вконтакте", true) || label.equals("vk", true) -> "vk" to 0xFF2787F5.toInt()
            label.contains("telegram", true) -> "➤" to 0xFF229ED9.toInt()
            label.contains("github", true) -> "⌘" to 0xFF343943.toInt()
            label.contains("google", true) -> "G" to 0xFF4285F4.toInt()
            label.contains("яндекс", true) -> "Я" to 0xFFFF3030.toInt()
            label.contains("reddit", true) -> "R" to 0xFFFF4500.toInt()
            else -> shortcut.symbol.take(2) to red
        }
        return LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(4), dp(9), dp(4), dp(7))
            background = rounded(surface, dp(17), 0xFF333743.toInt(), dp(1))
            minimumHeight = dp(96)
            elevation = dp(1).toFloat()
            isClickable = true
            isFocusable = true
            setOnClickListener { openUrl(shortcut.url) }
            setOnLongClickListener { showShortcutActions(shortcut, index); true }
            addView(TextView(this@MainActivity).apply {
                text = style.first
                textSize = if (style.first.length > 1) 15f else 21f
                typeface = Typeface.DEFAULT_BOLD
                gravity = Gravity.CENTER
                setTextColor(Color.WHITE)
                background = rounded(style.second, dp(14))
            }, LinearLayout.LayoutParams(dp(45), dp(45)))
            addView(text(label, 10.5f, white, true), marginParams(match(), wrap(), top = dp(7)))
        }
    }''')

s = replace_method(s, "addShortcutTile", r'''    private fun addShortcutTile(): View = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        gravity = Gravity.CENTER
        setPadding(dp(4), dp(9), dp(4), dp(7))
        background = rounded(0xFF21151D.toInt(), dp(17), 0xFF673047.toInt(), dp(1))
        minimumHeight = dp(96)
        isClickable = true
        isFocusable = true
        setOnClickListener { showShortcutEditor() }
        addView(TextView(this@MainActivity).apply {
            text = "+"
            textSize = 27f
            gravity = Gravity.CENTER
            setTextColor(redBright)
            background = rounded(0xFF351822.toInt(), dp(14))
        }, LinearLayout.LayoutParams(dp(45), dp(45)))
        addView(text("Добавить", 10.5f, white, true), marginParams(match(), wrap(), top = dp(7)))
    }''')

s = replace_method(s, "toolInfoTile", r'''    private fun toolInfoTile(icon: Int, title: String, subtitle: String): View {
        val tile = column(dp(10), dp(4)).apply {
            gravity = Gravity.CENTER
            background = rounded(surface, dp(17), 0xFF333743.toInt(), dp(1))
            minimumHeight = dp(98)
            elevation = dp(1).toFloat()
        }
        tile.addView(FrameLayout(this).apply {
            background = rounded(0xFF2A1721.toInt(), dp(12))
            addView(ImageView(this@MainActivity).apply {
                setImageResource(icon)
                imageTintList = android.content.res.ColorStateList.valueOf(redBright)
                contentDescription = title
            }, FrameLayout.LayoutParams(dp(23), dp(23), Gravity.CENTER))
        }, LinearLayout.LayoutParams(dp(42), dp(42)))
        tile.addView(text(title, 11f, white, true), marginParams(wrap(), wrap(), top = dp(6)))
        tile.addView(text(subtitle, 8.5f, muted), marginParams(wrap(), wrap(), top = dp(2)))
        return tile
    }''')

s = replace_method(s, "oniAiHeroPanel", r'''    private fun oniAiHeroPanel(): View {
        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(16), dp(14), dp(16), dp(14))
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(0xFF25151F.toInt(), 0xFF171922.toInt())).apply {
                cornerRadius = dp(22).toFloat()
                setStroke(dp(1), 0xFF713149.toInt())
            }
            elevation = dp(3).toFloat()
        }
        panel.addView(FrameLayout(this).apply {
            background = rounded(0xFF101219.toInt(), dp(18), 0xFF4F2A3A.toInt(), dp(1))
            addView(ImageView(this@MainActivity).apply {
                setImageResource(R.drawable.ic_oni_mark)
                scaleType = ImageView.ScaleType.FIT_CENTER
                contentDescription = "Эмблема ONI AI"
            }, FrameLayout.LayoutParams(dp(88), dp(88), Gravity.CENTER))
        }, LinearLayout.LayoutParams(dp(96), dp(96)))
        val labels = column(0, dp(4))
        labels.addView(text("ONI AI", 27f, white, true))
        labels.addView(text("Ваш интеллектуальный помощник", 11f, muted))
        labels.addView(text("ЛОКАЛЬНЫЕ И ОБЛАЧНЫЕ МОДЕЛИ", 9f, redBright, true), marginParams(wrap(), wrap(), top = dp(7)))
        panel.addView(labels, LinearLayout.LayoutParams(0, wrap(), 1f).apply { leftMargin = dp(13) })
        return panel
    }''')

s = replace_method(s, "showAi", r'''    private fun showAi() {
        screen = Screen.AI
        content.removeAllViews()
        val page = column(dp(12), dp(10))
        val provider = providerRepository.selected()
        page.addView(oniAiHeroPanel(), marginParams(match(), dp(126), bottom = dp(4)))

        val providerDetails = if (provider == OniProvider.LOCAL_GEMMA) {
            "Запросы и изображения обрабатываются на этом устройстве."
        } else {
            val config = providerRepository.settings(provider)
            "Модель: ${config.model}  •  API-ключ: ${if (config.apiKey.isNotBlank()) "сохранён" else if (provider.requiresApiKey) "не задан" else "не требуется"}"
        }
        val providerCard = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(14), dp(13), dp(12), dp(13))
            background = rounded(surface, dp(18), 0xFF3A3540.toInt(), dp(1))
        }
        val providerInfo = column(0, dp(4))
        providerInfo.addView(text("АКТИВНЫЙ ПРОВАЙДЕР", 9f, redBright, true))
        providerInfo.addView(text(provider.title, 16f, white, true))
        providerInfo.addView(text(providerDetails, 10f, muted))
        providerCard.addView(providerInfo, LinearLayout.LayoutParams(0, wrap(), 1f))
        providerCard.addView(secondaryButton("Изменить") { showAiProviderChooser() }.apply { textSize = 11f },
            LinearLayout.LayoutParams(wrap(), dp(44)).apply { leftMargin = dp(8) })
        page.addView(providerCard, marginParams(match(), wrap(), top = dp(6)))

        val modeRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(13), dp(7), dp(8), dp(7))
            background = rounded(surface2, dp(15), 0xFF353945.toInt(), dp(1))
        }
        val modeText = column(0, dp(2))
        modeText.addView(text("РЕЖИМ РАБОТЫ", 8.5f, muted, true))
        modeText.addView(text(aiModeTitle(selectedAiMode), 12f, white, true))
        modeRow.addView(modeText, LinearLayout.LayoutParams(0, wrap(), 1f))
        modeRow.addView(smallButton("Изменить  ›") { showAiModeChooser() }.apply { textSize = 10f; minHeight = dp(40) })
        page.addView(modeRow, marginParams(match(), wrap(), top = dp(7)))

        val historyEnabled = providerRepository.localHistoryEnabled()
        page.addView(actionRow(if (historyEnabled) "▣" else "▢", "Зашифрованная история: ${if (historyEnabled) "включена" else "выключена"}") {
            AlertDialog.Builder(this)
                .setTitle("Локальная память ONI")
                .setMessage(if (historyEnabled) {
                    "История диалога хранится на этом устройстве в зашифрованном виде. Отключить и удалить её?"
                } else {
                    "Разрешить ONI сохранять последние сообщения на этом устройстве? История будет зашифрована через Android Keystore и не синхронизируется. При облачном запросе выбранной модели передаётся контекст диалога, необходимый для ответа."
                })
                .setPositiveButton(if (historyEnabled) "Отключить и удалить" else "Включить") { _, _ ->
                    providerRepository.setLocalHistoryEnabled(!historyEnabled)
                    if (historyEnabled) {
                        aiConversationLog.clear()
                        aiExecutor.execute { localAi?.close(); localAi = null; runOnUiThread { showAi() } }
                    } else {
                        providerRepository.saveLocalHistory(aiConversationLog)
                        showAi()
                    }
                }
                .setNegativeButton("Отмена", null)
                .show()
        }, marginParams(match(), dp(58), top = dp(7)))

        if (provider != OniProvider.LOCAL_GEMMA) {
            val sharingEnabled = providerRepository.remoteImagesEnabled()
            page.addView(actionRow(if (sharingEnabled) "◉" else "◌", "Передача изображений: ${if (sharingEnabled) "разрешена" else "выключена"}") {
                AlertDialog.Builder(this)
                    .setTitle("Передача изображений в облако")
                    .setMessage(if (sharingEnabled) {
                        "Отключить отправку выбранных изображений удалённому провайдеру?"
                    } else {
                        "При включении выбранные изображения будут отправляться выбранному удалённому AI-провайдеру через интернет. Это может повлечь обработку данных провайдером и расходы по его тарифу. По умолчанию передача отключена. Разрешить?"
                    })
                    .setPositiveButton(if (sharingEnabled) "Отключить" else "Разрешить") { _, _ ->
                        providerRepository.setRemoteImagesEnabled(!sharingEnabled)
                        showAi()
                    }
                    .setNegativeButton("Отмена", null)
                    .show()
            }, marginParams(match(), dp(58), top = dp(6)))
        }

        if (provider == OniProvider.LOCAL_GEMMA) {
            val modelFile = OniLocalAiModel.modelFile(this)
            val modelExists = modelFile.isFile && modelFile.length() >= OniLocalAiModel.EXPECTED_BYTES
            val downloadId = prefs.getLong(OniLocalAiModel.PREFERENCE_DOWNLOAD_ID, -1L)
            val modelInvalid = prefs.getBoolean("oni_ai_model_invalid", false)
            val downloadStatus = if (downloadId > 0L) OniLocalAiModel.downloadStatus(this, downloadId) else ""
            val downloadFailed = downloadStatus.startsWith("Ошибка") || downloadStatus.contains("не найдена") ||
                (downloadStatus.startsWith("Загрузка завершена") && !modelExists)
            val modelCard = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setPadding(dp(14), dp(13), dp(14), dp(13))
                background = rounded(0xFF171B23.toInt(), dp(18), 0xFF49404A.toInt(), dp(1))
            }
            val modelHeader = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
            modelHeader.addView(text("ЛОКАЛЬНАЯ МОДЕЛЬ", 9f, redBright, true), LinearLayout.LayoutParams(0, wrap(), 1f))
            modelHeader.addView(text(OniLocalAiModel.APPROX_SIZE, 10f, white, true))
            modelCard.addView(modelHeader)
            modelCard.addView(text(OniLocalAiModel.MODEL_LABEL, 15f, white, true), marginParams(match(), wrap(), top = dp(5)))
            val modelStatus = when {
                localAi != null -> "Модель загружена в память и готова к работе."
                modelInvalid -> "Файл модели повреждён или не совпадает с контрольной суммой. Загрузите его заново."
                modelExists -> "Файл найден. При запуске будет проверена контрольная сумма SHA-256."
                downloadId > 0L -> downloadStatus
                else -> "Модель ещё не установлена. Она загружается отдельно от APK."
            }
            modelCard.addView(text(modelStatus, 10.5f, muted), marginParams(match(), wrap(), top = dp(5)))
            page.addView(modelCard, marginParams(match(), wrap(), top = dp(9)))

            if ((!modelExists || modelInvalid) && localAi == null) {
                val buttonLabel = when {
                    modelInvalid || downloadFailed -> "Повторить загрузку модели • ${OniLocalAiModel.APPROX_SIZE}"
                    downloadId > 0L -> "Обновить статус загрузки"
                    else -> "Скачать локальную модель • ${OniLocalAiModel.APPROX_SIZE}"
                }
                page.addView(primaryButton(buttonLabel) {
                    if (modelInvalid || downloadFailed || downloadId <= 0L) startLocalAiModelDownload() else showAi()
                }, marginParams(match(), dp(54), top = dp(7)))
            } else if (localAi == null && !localAiBusy) {
                page.addView(primaryButton("Запустить локальный ONI AI") { initializeLocalAi() }, marginParams(match(), dp(54), top = dp(7)))
            }
            if (localAiBusy) {
                page.addView(text("ONI AI загружает модель или формирует ответ. Это может занять время на мобильном CPU…", 11f, redBright), marginParams(match(), wrap(), top = dp(8)))
            }
            page.addView(text("Модель работает на устройстве. Текст и изображения не отправляются в облако. Для модели нужно около 2.48 GB свободного места; скорость зависит от RAM и процессора телефона.", 10f, muted), marginParams(match(), wrap(), top = dp(8)))
        }

        page.addView(sectionTitle("СООБЩЕНИЕ ДЛЯ ${provider.title.uppercase()}"), marginParams(match(), wrap(), top = dp(18), bottom = dp(2)))
        val prompt = EditText(this).apply {
            hint = "Напишите вопрос для ONI AI…"
            setHintTextColor(muted)
            setTextColor(white)
            textSize = 14f
            minLines = 4
            maxLines = 6
            gravity = Gravity.TOP
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE or InputType.TYPE_TEXT_FLAG_CAP_SENTENCES
            background = rounded(0xFF1D222C.toInt(), dp(17), 0xFF45414B.toInt(), dp(1))
            setPadding(dp(14), dp(14), dp(14), dp(14))
        }
        aiPromptField = prompt
        page.addView(prompt, marginParams(match(), wrap(), top = dp(5)))

        val attachmentLabels = listOfNotNull(
            selectedAiImage?.let { "Фото: ${it.name}" },
            selectedAiDocumentName?.let { "Файл: $it" }
        ).ifEmpty { listOf("Вложения не выбраны") }
        page.addView(text(attachmentLabels.joinToString("  •  "), 10f, muted), marginParams(match(), wrap(), top = dp(7)))
        val mediaRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        mediaRow.addView(secondaryButton("Фото") { pickAiImage() }, LinearLayout.LayoutParams(0, dp(46), 1f).apply { rightMargin = dp(4) })
        mediaRow.addView(secondaryButton("Файл") { pickAiDocument() }, LinearLayout.LayoutParams(0, dp(46), 1f).apply { leftMargin = dp(4); rightMargin = dp(4) })
        mediaRow.addView(secondaryButton("Голос") { startOnDeviceSpeechInput() }, LinearLayout.LayoutParams(0, dp(46), 1f).apply { leftMargin = dp(4) })
        page.addView(mediaRow, marginParams(match(), dp(46), top = dp(8)))
        val sendLabel = when {
            activeRemoteAiClient != null -> "Остановить ответ"
            localAiBusy -> "Локальная модель отвечает…"
            else -> "Отправить запрос"
        }
        page.addView(primaryButton(sendLabel) {
            when {
                activeRemoteAiClient != null -> cancelRemoteAiRequest()
                localAiBusy -> Toast.makeText(this, "Локальная Gemma выполняет запрос. Прерывание зависит от движка LiteRT-LM.", Toast.LENGTH_LONG).show()
                else -> submitAiPrompt(prompt.text.toString())
            }
        }, marginParams(match(), dp(54), top = dp(8)))

        kuroganeVoiceReady = OniKuroganeVoiceModel.isInstalled(this)
        val voiceDownloadId = prefs.getLong(OniKuroganeVoiceModel.PREFERENCE_DOWNLOAD_ID, -1L)
        val voiceState = when {
            voicePlaybackActive -> "ONI Voice: Kurogane • собственный нейросетевой голос • воспроизведение"
            kuroganeVoiceReady -> "ONI Voice: Kurogane • собственный движок • полностью офлайн"
            voiceDownloadId > 0L -> "ONI Voice: загружается русская голосовая модель…"
            else -> "Собственный голос ONI ещё не установлен. После загрузки работает без интернета."
        }
        val voiceCard = column(dp(12), dp(6)).apply { background = rounded(surface, dp(17), 0xFF383B45.toInt(), dp(1)) }
        voiceCard.addView(sectionTitle("ГОЛОС ONI"))
        voiceCard.addView(text(voiceState, 10.5f, if (kuroganeVoiceReady) 0xFF9BD6B0.toInt() else muted))
        val voiceControls = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val setupLabel = when {
            kuroganeVoiceReady -> "Настроить Kurogane"
            voiceDownloadId > 0L -> "Статус загрузки"
            else -> "Установить свой голос"
        }
        voiceControls.addView(secondaryButton(setupLabel) {
            if (voiceDownloadId > 0L && !kuroganeVoiceReady) showKuroganeVoiceManager()
            else if (!kuroganeVoiceReady) startKuroganeVoiceDownload()
            else showKuroganeVoiceManager()
        }, LinearLayout.LayoutParams(0, dp(46), 1f).apply { rightMargin = dp(4) })
        val voiceAction = if (voicePlaybackActive) secondaryButton("Остановить голос") { stopTtsPlayback() } else secondaryButton("Проверить голос") { playKuroganeSample() }
        voiceControls.addView(voiceAction, LinearLayout.LayoutParams(0, dp(46), 1f).apply { leftMargin = dp(4) })
        voiceCard.addView(voiceControls, marginParams(match(), dp(46), top = dp(4)))
        page.addView(voiceCard, marginParams(match(), wrap(), top = dp(11)))
        page.addView(text("Kurogane использует отдельную русскую нейросетевую модель ONI Voice. Синтез выполняется внутри приложения через собственный локальный движок, а не через голоса, установленные в Android. Голосовой ввод остаётся отдельной системной функцией распознавания речи.", 9.5f, muted), marginParams(match(), wrap(), top = dp(7)))

        if (aiConversationLog.isNotEmpty()) {
            page.addView(sectionTitle("ДИАЛОГ"), marginParams(match(), wrap(), top = dp(16), bottom = dp(3)))
            aiLiveResponseView = null
            aiConversationLog.takeLast(16).forEach { line ->
                val userLine = line.startsWith("Вы:")
                val bubble = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(dp(12), dp(10), dp(12), dp(10))
                    background = rounded(if (userLine) 0xFF2B1721.toInt() else 0xFF1A1E27.toInt(), dp(15), if (userLine) 0xFF713047.toInt() else 0xFF343945.toInt(), dp(1))
                }
                val lineView = text(line, 12f, if (userLine) white else 0xFFE4E6EC.toInt(), userLine)
                if (!userLine && localAiBusy && line == "ONI AI: ") aiLiveResponseView = lineView
                bubble.addView(lineView)
                page.addView(bubble, marginParams(if (userLine) (match() * 0.94f).toInt() else match(), wrap(), top = dp(5)))
            }
            page.addView(secondaryButton("Очистить диалог") {
                aiConversationLog.clear()
                providerRepository.clearLocalHistory()
                aiExecutor.execute { localAi?.close(); localAi = null; runOnUiThread { showAi() } }
            }, marginParams(match(), dp(44), top = dp(8)))
        }
        content.addView(wrapScroll(page))
        refreshShellNav()
    }''')

s = replace_method(s, "showDeveloper", r'''    private fun showDeveloper() {
        screen = Screen.DEVELOPER
        content.removeAllViews()
        val page = column(dp(12), dp(10))
        page.addView(sectionTitle("ПРОЕКТ И КОМАНДА"), marginParams(match(), wrap(), bottom = dp(2)))
        val brandCard = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(18), dp(20), dp(18), dp(20))
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(0xFF25151F.toInt(), 0xFF171922.toInt())).apply {
                cornerRadius = dp(23).toFloat()
                setStroke(dp(1), 0xFF6E3048.toInt())
            }
            elevation = dp(3).toFloat()
        }
        brandCard.addView(FrameLayout(this).apply {
            background = rounded(0xFF11141B.toInt(), dp(20), 0xFF53283A.toInt(), dp(1))
            addView(ImageView(this@MainActivity).apply {
                setImageResource(R.drawable.ic_oni_mark)
                scaleType = ImageView.ScaleType.FIT_CENTER
                contentDescription = "Эмблема ONI Browser"
            }, FrameLayout.LayoutParams(dp(100), dp(100), Gravity.CENTER))
        }, LinearLayout.LayoutParams(dp(112), dp(112)))
        brandCard.addView(text("SKLEO", 30f, white, true), marginParams(wrap(), wrap(), top = dp(9)))
        brandCard.addView(text("РАЗРАБОТЧИК ONI BROWSER", 10f, redBright, true), marginParams(wrap(), wrap(), top = dp(4)))
        page.addView(brandCard, marginParams(match(), wrap(), top = dp(5)))

        val intro = column(dp(14), dp(5)).apply { background = rounded(surface, dp(18), 0xFF363A45.toInt(), dp(1)) }
        intro.addView(text("ONI Browser", 17f, white, true))
        intro.addView(text("Android-браузер с акцентом на скорость, приватность, безопасность и продуманный интерфейс.", 12f, muted))
        page.addView(intro, marginParams(match(), wrap(), top = dp(10)))

        page.addView(sectionTitle("СВЯЗЬ"), marginParams(match(), wrap(), top = dp(14), bottom = dp(3)))
        page.addView(socialRow(R.drawable.ic_telegram, "Telegram", "t.me/skleo_official") {
            openExternal("https://t.me/skleo_official")
        }, marginParams(match(), dp(68), bottom = dp(7)))
        page.addView(socialRow(R.drawable.ic_vk, "ВКонтакте", "vk.com/skleo_official") {
            openExternal("https://vk.com/skleo_official")
        }, marginParams(match(), dp(68), bottom = dp(7)))

        page.addView(sectionTitle("ИНФОРМАЦИЯ О ПРИЛОЖЕНИИ"), marginParams(match(), wrap(), top = dp(14), bottom = dp(4)))
        val info = column(dp(6), dp(5)).apply { background = rounded(surface, dp(18), 0xFF343843.toInt(), dp(1)) }
        info.addView(detailRow("Версия браузера", appVersionName()))
        info.addView(detailRow("Движок", "Mozilla GeckoView"))
        info.addView(detailRow("Платформа", "Android 14+"))
        info.addView(detailRow("Лицензия приложения", "Не указана в проекте"))
        page.addView(info, marginParams(match(), wrap()))
        page.addView(text("Спасибо, что используете ONI Browser.", 11f, muted), marginParams(match(), wrap(), top = dp(14), bottom = dp(8)))
        content.addView(wrapScroll(page))
        refreshShellNav()
    }''')

s = replace_method(s, "showMenu", r'''    private fun showMenu() {
        screen = Screen.MENU
        content.removeAllViews()
        val page = column(dp(12), dp(10))
        page.addView(text("Меню", 27f, white, true))
        page.addView(text("Управление браузером и инструментами ONI", 11f, muted), marginParams(match(), wrap(), top = dp(3), bottom = dp(6)))

        fun menuTile(symbol: String, label: String, action: () -> Unit): View {
            val tile = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(12), dp(10), dp(12), dp(10))
                background = rounded(surface, dp(16), 0xFF353A45.toInt(), dp(1))
                minimumHeight = dp(82)
                isClickable = true
                isFocusable = true
                setOnClickListener { action() }
            }
            tile.addView(TextView(this).apply {
                text = symbol
                textSize = 19f
                gravity = Gravity.CENTER
                setTextColor(redBright)
                background = rounded(0xFF2B1822.toInt(), dp(11))
            }, LinearLayout.LayoutParams(dp(34), dp(34)))
            tile.addView(text(label, 11f, white, true), marginParams(match(), wrap(), top = dp(7)))
            return tile
        }
        fun addGroup(title: String, entries: List<Triple<String, String, () -> Unit>>) {
            page.addView(sectionTitle(title), marginParams(match(), wrap(), top = dp(13), bottom = dp(4)))
            entries.chunked(2).forEach { pair ->
                val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
                pair.forEach { (symbol, label, action) ->
                    row.addView(menuTile(symbol, label, action), LinearLayout.LayoutParams(0, dp(84), 1f).apply {
                        setMargins(dp(3), dp(3), dp(3), dp(3))
                    })
                }
                if (pair.size == 1) row.addView(View(this), LinearLayout.LayoutParams(0, dp(84), 1f))
                page.addView(row)
            }
        }

        addGroup("БРАУЗЕР", listOf(
            Triple("⌂", "Главная", { showHome() }),
            Triple("▣", "Вкладки", { showTabs() }),
            Triple("☆", "Закладки", { showBookmarks() }),
            Triple("◷", "История", { showHistory() }),
            Triple("↓", "Загрузки", { showDownloads() })
        ))
        addGroup("ПРИВАТНОСТЬ И ЗАЩИТА", listOf(
            Triple("◉", "Приватность и инкогнито", { showPrivacy() }),
            Triple("◇", "Безопасность ONI", { showSecurity() }),
            Triple("◎", "Разрешения сайтов", { showSitePermissions() }),
            Triple("⌁", "Производительность", { showPerformance() })
        ))
        addGroup("ИНСТРУМЕНТЫ", listOf(
            Triple("▤", "Сохранённые страницы", { showOfflinePages() }),
            Triple("⌘", "Расширения Firefox", { showExtensions() }),
            Triple("⇧", "Резервная копия", { showBackupManager() }),
            Triple("ⓘ", "Диагностика ONI", { showDiagnostics() }),
            Triple("⌕", "Поисковая система", { chooseSearchEngine() })
        ))
        addGroup("ONI", listOf(
            Triple("✦", "ONI AI", { showAi() }),
            Triple("鬼", "О разработчике", { showDeveloper() })
        ))
        content.addView(wrapScroll(page))
        refreshShellNav()
    }''')

# Shared visual components ensure the rest of the app uses the same design language.
s = replace_method(s, "socialRow", r'''    private fun socialRow(icon: Int, title: String, subtitle: String, action: () -> Unit): View {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(13), dp(10), dp(13), dp(10))
            background = rounded(surface, dp(17), 0xFF373B46.toInt(), dp(1))
            elevation = dp(1).toFloat()
            isClickable = true
            isFocusable = true
            setOnClickListener { action() }
        }
        row.addView(FrameLayout(this).apply {
            background = rounded(0xFF202630.toInt(), dp(15))
            addView(ImageView(this@MainActivity).apply { setImageResource(icon); scaleType = ImageView.ScaleType.FIT_CENTER },
                FrameLayout.LayoutParams(dp(42), dp(42), Gravity.CENTER))
        }, LinearLayout.LayoutParams(dp(48), dp(48)))
        val labels = column(0, dp(3))
        labels.addView(text(title, 15f, white, true))
        labels.addView(text(subtitle, 10.5f, muted))
        row.addView(labels, LinearLayout.LayoutParams(0, wrap(), 1f).apply { leftMargin = dp(12) })
        row.addView(text("↗", 19f, redBright, true))
        return row
    }''')

s = replace_method(s, "detailRow", r'''    private fun detailRow(label: String, value: String): View {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(10), dp(11), dp(10), dp(11))
            minimumHeight = dp(50)
            background = rounded(0xFF1C2029.toInt(), dp(13), 0xFF343944.toInt(), dp(1))
        }
        row.addView(text(label, 11f, muted), LinearLayout.LayoutParams(0, wrap(), 1f))
        row.addView(text(value, 11.5f, white, true))
        return row
    }''')

s = replace_method(s, "actionRow", r'''    private fun actionRow(symbol: String, label: String, action: () -> Unit): View {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(11), dp(8), dp(12), dp(8))
            minimumHeight = dp(58)
            background = rounded(surface, dp(16), 0xFF353A45.toInt(), dp(1))
            isClickable = true
            isFocusable = true
            setOnClickListener { action() }
        }
        row.addView(TextView(this).apply {
            text = symbol
            textSize = 18f
            gravity = Gravity.CENTER
            setTextColor(redBright)
            background = rounded(0xFF2B1822.toInt(), dp(12))
        }, LinearLayout.LayoutParams(dp(38), dp(38)))
        row.addView(text(label, 12.5f, white, true), LinearLayout.LayoutParams(0, wrap(), 1f).apply { leftMargin = dp(10) })
        row.addView(text("›", 21f, muted, true))
        return row
    }''')

s = replace_method(s, "infoTile", r'''    private fun infoTile(glyph: String, title: String, subtitle: String): View {
        val tile = column(dp(13), dp(5)).apply {
            gravity = Gravity.CENTER
            background = rounded(surface, dp(17), 0xFF343944.toInt(), dp(1))
        }
        tile.addView(text(glyph, 25f, redBright, true))
        tile.addView(text(title, 13f, white, true))
        tile.addView(text(subtitle, 10f, muted))
        return tile
    }''')

s = replace_method(s, "sectionTitle", r'''    private fun sectionTitle(value: String) = text(value, 10f, redBright, true).apply {
        letterSpacing = 0.09f
    }''')

s = replace_method(s, "smallButton", r'''    private fun smallButton(value: String, action: () -> Unit): TextView = TextView(this).apply {
        text = value
        textSize = 14f
        typeface = Typeface.create("sans-serif", Typeface.BOLD)
        setTextColor(white)
        gravity = Gravity.CENTER
        minWidth = dp(48)
        minHeight = dp(46)
        setPadding(dp(10), dp(7), dp(10), dp(7))
        background = rounded(surface2, dp(14), 0xFF424653.toInt(), dp(1))
        isClickable = true
        isFocusable = true
        setOnClickListener { action() }
    }''')

s = replace_method(s, "secondaryButton", r'''    private fun secondaryButton(value: String, action: () -> Unit): TextView = TextView(this).apply {
        text = value
        textSize = 12f
        typeface = Typeface.create("sans-serif", Typeface.BOLD)
        setTextColor(white)
        gravity = Gravity.CENTER
        minHeight = dp(48)
        setPadding(dp(13), dp(9), dp(13), dp(9))
        background = rounded(0xFF20242D.toInt(), dp(15), 0xFF48434D.toInt(), dp(1))
        isClickable = true
        isFocusable = true
        setOnClickListener { action() }
    }''')

s = replace_method(s, "primaryButton", r'''    private fun primaryButton(value: String, action: () -> Unit): TextView = TextView(this).apply {
        text = value
        textSize = 14f
        typeface = Typeface.create("sans-serif", Typeface.BOLD)
        setTextColor(Color.WHITE)
        gravity = Gravity.CENTER
        minHeight = dp(52)
        setPadding(dp(15), dp(9), dp(15), dp(9))
        background = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(redBright, red)).apply {
            cornerRadius = dp(16).toFloat()
            setStroke(dp(1), 0xFFFF7895.toInt())
        }
        elevation = dp(2).toFloat()
        isClickable = true
        isFocusable = true
        setOnClickListener { action() }
    }''')

s = replace_method(s, "text", r'''    private fun text(value: String, size: Float, color: Int, bold: Boolean = false): TextView = TextView(this).apply {
        text = value
        textSize = size
        setTextColor(color)
        includeFontPadding = false
        typeface = Typeface.create(if (bold) "sans-serif-condensed" else "sans-serif", if (bold) Typeface.BOLD else Typeface.NORMAL)
        setLineSpacing(dp(2).toFloat(), 1.02f)
    }''')

MAIN.write_text(s, encoding="utf-8")

# Mark the visual overhaul as a new alpha build without changing the app id.
app_gradle = ROOT / "app/build.gradle.kts"
gradle_source = app_gradle.read_text(encoding="utf-8")
gradle_source = gradle_source.replace("versionCode = 38", "versionCode = 39")
gradle_source = gradle_source.replace('versionName = "3.8.0-alpha"', 'versionName = "3.9.0-alpha"')
app_gradle.write_text(gradle_source, encoding="utf-8")

# Keep the design specification aligned with the actual UI shipped by this build.
design = ROOT / "DESIGN_SYSTEM.md"
if design.exists():
    design_text = design.read_text(encoding="utf-8")
    design_text = design_text.replace("Design System 1.0", "Design System 2.0")
    design_text += "\n\n## Visual refresh 2.0\n\n- Глубокий графитовый фон и более спокойные приподнятые поверхности.\n- Красный акцент используется точечно: активные состояния, основные действия и фирменные маркеры.\n- Главная получила новый hero-блок, адресную строку, быстрые ссылки, инструменты и карточку активной сессии.\n- ONI AI перегруппирован вокруг провайдера, режима, локальной модели, поля запроса, вложений, голоса и карточек сообщений.\n- Меню использует сетку разделов; социальные ссылки и сведения о приложении приведены к единому виду.\n- Нижняя навигация, кнопки, строки действий и информационные карточки унифицированы для остальных экранов.\n"
    design.write_text(design_text, encoding="utf-8")

changelog = ROOT / "CHANGELOG.md"
if changelog.exists():
    log_text = changelog.read_text(encoding="utf-8")
    if "## 3.9.0-alpha" not in log_text:
        log_text = "## 3.9.0-alpha — Visual redesign\n\n- Полностью обновлены главная страница, ONI AI, меню и экран разработчика.\n- Унифицированы нижняя навигация, карточки, кнопки, типографика и цветовые состояния остальных экранов.\n- Обновлены версия приложения и номер сборки. Функции браузера и ONI AI сохранены.\n\n" + log_text
    changelog.write_text(log_text, encoding="utf-8")

print("ONI 3.9.0-alpha visual redesign applied: palette, navigation, home, AI, developer, menu, shared components and release metadata.")
