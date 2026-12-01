# JARVIS

JARVIS is a Windows desktop assistant built with Python and a web-based UI.

## Prerequisites

Before installing or running JARVIS, install the following separately:

1. **Ollama for Windows** — download it from https://ollama.com/download
2. **GPT-OSS 20B model** — after installing Ollama, open Command Prompt and run:

```cmd
ollama pull gpt-oss:20b
```

3. Make sure the Ollama service is running before launching JARVIS.

You can verify that the model is available with:

```cmd
ollama list
```

The model list should contain `gpt-oss:20b`.

> **Important:** JARVIS does not bundle Ollama or the GPT-OSS model. Both are separate prerequisites and must be installed on your computer before you can use JARVIS. The GPT-OSS model can require substantial system memory and storage.

## Installation
You can open the `main.py` if already installed python and `requirements.txt` you can use Jarvis
The Windows installer (`JARVIS-Setup.exe`) will be published in the **Releases** section when a packaged build is available.

After downloading the installer:
1. Confirm that Ollama is installed.
2. Confirm that `gpt-oss:20b` has been downloaded.
3. Confirm that Ollama is running.
4. Run `JARVIS-Setup.exe` and follow the setup wizard. OR just open `main.py`

## Troubleshooting

- If the `ollama` command is not recognized, install Ollama and reopen Command Prompt.
- If `gpt-oss:20b` is missing from `ollama list`, run `ollama pull gpt-oss:20b`.
- If JARVIS cannot connect to the model, make sure the Ollama application/service is running.

## Release status

The repository setup and prerequisite documentation are being prepared. A downloadable Windows installer will be added to GitHub Releases after it has been built and tested.

## License

A license has not yet been specified.
