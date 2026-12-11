local K = require("modules.rebind")

hl.bind(K("Print"), hl.dsp.exec_cmd("vyrn-cmd-ryoshot"))
hl.bind(K("SHIFT + Print"), hl.dsp.exec_cmd("env RYOSHOT_MODE=monitor vyrn-cmd-ryoshot"))
