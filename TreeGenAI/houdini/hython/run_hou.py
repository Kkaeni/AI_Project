import sys


HOUDINI_PY_PATH = (
    r"C:\Program Files\Side Effects Software\Houdini 22.0.508\houdini\python3.13libs"
)


def get_hou():
    """열린 Houdini에 연결하고 hou 모듈을 반환한다."""
    global _connection  # 함수가 끝난 뒤에도 연결 객체를 유지한다.

    if HOUDINI_PY_PATH not in sys.path:
        sys.path.append(HOUDINI_PY_PATH)

    import hrpyc

    _connection, hou = hrpyc.import_remote_module(
        server="127.0.0.1",
        port=9090,
    )
    return hou
