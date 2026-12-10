#define PY_SSIZE_T_CLEAN
#include <Python.h>

static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT,
    "_simulator_marker",
    "Native marker for the iOS simulator integration test harness.",
    -1,
    NULL,
    NULL,
    NULL,
    NULL,
    NULL,
};

PyMODINIT_FUNC PyInit__simulator_marker(void) {
    return PyModule_Create(&module);
}
