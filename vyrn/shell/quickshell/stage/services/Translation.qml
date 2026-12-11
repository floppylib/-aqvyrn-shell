pragma Singleton

import QtQuick
import VYRN.Ui.Singletons as VYRNUi

QtObject {
    readonly property string languageCode: VYRNUi.I18n.lang
    function tr(text) {
        return VYRNUi.I18n.tr(text)
    }
}
