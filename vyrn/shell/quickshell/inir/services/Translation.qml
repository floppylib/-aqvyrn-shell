pragma ComponentBehavior: Bound
pragma Singleton

import QtQuick
import VYRN.Ui.Singletons as VYRNUi

QtObject {
    readonly property var locale: {
        const language = VYRNUi.I18n.langs.find(entry => entry.code === VYRNUi.I18n.lang)
        const localeName = String(language?.locale ?? VYRNUi.I18n.lang).split(".")[0]
        return Qt.locale(localeName)
    }

    function tr(text) {
        return VYRNUi.I18n.tr(text)
    }
}
