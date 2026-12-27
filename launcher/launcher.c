/* SmartCareerAssistant.exe: runs launch.ps1 from the same folder.
   Build: python -m ziglang cc -target x86_64-windows-gnu -municode -O2 -s launcher/launcher.c -o SmartCareerAssistant.exe */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

int wmain(void) {
    wchar_t dir[32768], cmd[33000];
    DWORD n = GetModuleFileNameW(NULL, dir, 32768);
    if (n == 0 || n >= 32768) return 1;
    *wcsrchr(dir, L'\\') = 0;
    SetCurrentDirectoryW(dir);
    swprintf(cmd, 33000, L"powershell -NoProfile -ExecutionPolicy Bypass -File \"%ls\\launch.ps1\"", dir);
    int code = _wsystem(cmd);
    if (code != 0) {
        wprintf(L"\nThe app stopped with an error. Read the message above.\n");
        system("pause");
    }
    return code;
}
