"""Bridge IDF-generated certificate assembly to PlatformIO's SCons build.

pioarduino 55.03.37 does not execute these managed components' CMake custom
commands. Use ESP-IDF's own embed helper before SCons checks their .S inputs.
These are upstream public trust certificates, not device keys.
"""
Import("env")
from pathlib import Path
import os
import subprocess

platform=env.PioPlatform()
root=Path(env.subst('$PROJECT_DIR'))
build=Path(env.subst('$BUILD_DIR')).resolve()
cmake=Path(platform.get_package_dir('tool-cmake'))/'bin'/('cmake.exe' if os.name=='nt' else 'cmake')
helper=Path(platform.get_package_dir('framework-espidf'))/'tools/cmake/scripts/data_file_embed_asm.cmake'
for component in ('espressif__esp_insights','espressif__esp_rainmaker'):
    for cert in (root/'managed_components'/component/'server_certs').glob('*.crt'):
        output=build/(cert.name+'.S')
        if output.exists() and output.stat().st_mtime>=cert.stat().st_mtime:continue
        subprocess.run([str(cmake),'-D',f'DATA_FILE={cert.resolve()}',
                        '-D',f'SOURCE_FILE={output}','-D','FILE_TYPE=TEXT',
                        '-P',str(helper)],check=True)
