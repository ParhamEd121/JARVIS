import platform
import re
import shutil
import subprocess

import psutil


class SystemInfo:

    # =========================================
    # OS
    # =========================================

    def get_os(self):

        system = platform.system()
        release = platform.release()
        version = platform.version()

        windows_name = self._get_windows_name(
            version
        )

        return {
            "system": system,
            "name": windows_name,
            "release": release,
            "version": version,
            "machine": platform.machine(),
        }


    def _get_windows_name(self, version):

        if platform.system() != "Windows":
            return platform.system()

        try:

            build_match = re.search(
                r"\b(\d{5})\b",
                version
            )

            if build_match:

                build = int(
                    build_match.group(1)
                )

                if build >= 22000:
                    return "Windows 11"

                return "Windows 10"

        except Exception:
            pass

        return "Windows"


    # =========================================
    # CPU
    # =========================================

    def get_cpu(self):

        name = self._get_real_cpu_name()

        family = self._get_cpu_family(
            name
        )

        generation = self._get_cpu_generation(
            name
        )

        return {
            "name": name,
            "family": family,
            "generation": generation,
            "cores": psutil.cpu_count(
                logical=False
            ),
            "threads": psutil.cpu_count(
                logical=True
            ),
            "usage": psutil.cpu_percent(
                interval=0.1
            ),
        }


    def _get_real_cpu_name(self):

        try:

            output = subprocess.check_output(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "(Get-CimInstance Win32_Processor).Name"
                ],
                text=True,
                timeout=2,
                creationflags=subprocess.CREATE_NO_WINDOW,
            ).strip()

            if output:
                return self._clean_cpu_name(
                    output.splitlines()[0]
                )

        except Exception:
            pass


        # Fallback
        fallback = platform.processor()

        return self._clean_cpu_name(
            fallback
        )


    def _clean_cpu_name(self, name):

        if not name:

            return "CPU"


        name = name.replace(
            "(R)",
            ""
        )

        name = name.replace(
            "(TM)",
            ""
        )

        name = name.replace(
            "CPU",
            ""
        )

        name = name.replace(
            "Processor",
            ""
        )

        name = re.sub(
            r"\s+",
            " ",
            name
        ).strip()


        # -------------------------------------
        # Intel
        # -------------------------------------

        intel_match = re.search(
            r"(Intel.*?(?:i[3579]|Core Ultra)[^,\n]*)",
            name,
            re.IGNORECASE
        )

        if intel_match:

            intel_name = intel_match.group(
                1
            ).strip()

            return intel_name


        # -------------------------------------
        # AMD
        # -------------------------------------

        amd_match = re.search(
            r"(AMD.*?Ryzen[^,\n]*)",
            name,
            re.IGNORECASE
        )

        if amd_match:

            amd_name = amd_match.group(
                1
            ).strip()

            return amd_name


        return name


    def _get_cpu_family(self, name):

        if not name:
            return "Unknown"


        intel_match = re.search(
            r"(Intel\s+Core\s+i[3579])",
            name,
            re.IGNORECASE
        )

        if intel_match:

            return intel_match.group(
                1
            )


        amd_match = re.search(
            r"(AMD\s+Ryzen\s+[3579])",
            name,
            re.IGNORECASE
        )

        if amd_match:

            return amd_match.group(
                1
            )


        return "CPU"


    def _get_cpu_generation(self, name):

        if not name:
            return "Unknown"


        # -------------------------------------
        # Intel Core
        # -------------------------------------

        intel_match = re.search(
            r"\bi[3579][-\s]?(\d{4,5})",
            name,
            re.IGNORECASE
        )

        if intel_match:

            model = intel_match.group(
                1
            )

            generation = (
                int(model[:2])
                if len(model) == 5
                else int(model[:2])
            )

            return f"{generation}th Gen"


        # -------------------------------------
        # AMD Ryzen
        # -------------------------------------

        amd_match = re.search(
            r"Ryzen\s+[3579]\s+(\d{4})",
            name,
            re.IGNORECASE
        )

        if amd_match:

            model = amd_match.group(
                1
            )

            generation = model[0]

            return f"{generation}th Gen"


        return "Unknown"


    # =========================================
    # MEMORY
    # =========================================

    def get_memory(self):

        memory = psutil.virtual_memory()

        return {
            "total": memory.total,
            "available": memory.available,
            "used": memory.used,
            "percent": memory.percent,
        }


    # =========================================
    # DISK
    # =========================================

    def get_disk(self):

        disk = psutil.disk_usage("/")

        return {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent,
        }


    # =========================================
    # NVIDIA GPU
    # =========================================

    def get_gpu(self):

        try:

            result = shutil.which(
                "nvidia-smi"
            )

            if not result:

                return {
                    "available": False,
                    "name": "NVIDIA GPU NOT FOUND",
                    "usage": None,
                    "memory_used": None,
                    "memory_total": None,
                    "memory_percent": None,
                }


            output = subprocess.check_output(
                [
                    result,
                    "--query-gpu=name,utilization.gpu,"
                    "memory.used,memory.total",
                    "--format=csv,noheader,nounits",
                ],
                text=True,
                timeout=2,
            ).strip()


            if not output:

                return {
                    "available": False,
                    "name": "NVIDIA GPU NOT FOUND",
                    "usage": None,
                    "memory_used": None,
                    "memory_total": None,
                    "memory_percent": None,
                }


            line = output.splitlines()[0]

            parts = [
                item.strip()
                for item in line.split(",")
            ]


            name = parts[0]

            usage = float(parts[1])

            memory_used = float(parts[2])

            memory_total = float(parts[3])


            memory_percent = (
                (memory_used / memory_total) * 100
                if memory_total > 0
                else 0
            )


            return {
                "available": True,
                "name": name,
                "usage": usage,
                "memory_used": memory_used,
                "memory_total": memory_total,
                "memory_percent": round(
                    memory_percent,
                    1
                ),
            }


        except Exception:

            return {
                "available": False,
                "name": "NVIDIA GPU ERROR",
                "usage": None,
                "memory_used": None,
                "memory_total": None,
                "memory_percent": None,
            }


    # =========================================
    # ALL
    # =========================================

    def get_all(self):

        return {
            "os": self.get_os(),
            "cpu": self.get_cpu(),
            "memory": self.get_memory(),
            "disk": self.get_disk(),
            "gpu": self.get_gpu(),
        }