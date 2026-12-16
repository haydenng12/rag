# Research datasets on Windows

Follow these steps in PowerShell, one block at a time. They are manual setup instructions. The RAG application does not download or evaluate these datasets yet. Use the existing DocILE installation separately. No DocILE token is needed here.

## 1. Prepare a local folder

Use a directory outside the public repository. Check that curl.exe and tar.exe are available. Allow roughly 15–20 GB of free space as a planning buffer for archives, extraction and large file counts. Actual usage depends on the filesystem.

```powershell
$root = Join-Path $HOME 'datasets'
New-Item -ItemType Directory -Force -Path "$root\financebench", "$root\fintabnet-c" | Out-Null
Get-Command curl.exe, tar.exe
Get-PSDrive -PSProvider FileSystem
```

Run all blocks in the same terminal. After closing PowerShell, repeat the setup block and the relevant variable assignments. Each curl command shows progress. Wait for the prompt to return and check the exit status before extracting. If interrupted, rerun that download block only. Skip completed files. If the server refuses a range request, validate the existing file first. If incomplete, rename it with a .partial suffix and restart that file from zero. Do not append to an archive from another revision.

## 2. FinanceBench first

The [Patronus AI snapshot](https://github.com/patronus-ai/financebench/tree/cc39aeb4afdf33909ee1412188bf89035950c2eb) includes both JSONL files and the filing PDFs. Use the GitHub archive so one download covers both. The [dataset card](https://huggingface.co/datasets/PatronusAI/financebench) lists CC BY-NC 4.0. Keep this research copy local, preserve attribution and review source filing terms separately.

```powershell
Set-Location "$root\financebench"
$fb = 'cc39aeb4afdf33909ee1412188bf89035950c2eb'
curl.exe -fL --retry 3 -C - -o financebench.zip "https://github.com/patronus-ai/financebench/archive/$fb.zip"
if ($LASTEXITCODE -ne 0) { throw 'FinanceBench download did not finish' }
```

Extract into the current folder. Extraction may be quiet for several minutes. The local SHA-256 is a record of your download, not an upstream checksum. Retain it with the source revision.

```powershell
Get-FileHash .\financebench.zip -Algorithm SHA256
tar.exe -xf .\financebench.zip
if ($LASTEXITCODE -ne 0) { throw 'ZIP extraction failed' }
Set-Location ".\financebench-$fb"
$questions = @(Get-Content .\data\financebench_open_source.jsonl -Encoding UTF8 | ForEach-Object { $_ | ConvertFrom-Json -ErrorAction Stop })
$documents = @(Get-Content .\data\financebench_document_information.jsonl -Encoding UTF8 | ForEach-Object { $_ | ConvertFrom-Json -ErrorAction Stop })
$pdfs = @(Get-ChildItem .\pdfs -File -Filter '*.pdf' -Recurse)
$ids = @($questions.financebench_id | Sort-Object -Unique)
$missing = @($questions.evidence.evidence_doc_name | Sort-Object -Unique | Where-Object { $_ -notin $pdfs.BaseName })
[pscustomobject]@{
    Questions = $questions.Count
    UniqueIDs = $ids.Count
    DocumentRows = $documents.Count
    PDFs = $pdfs.Count
    UnmatchedEvidenceNames = $missing.Count
}
```

Expect 150 questions and 150 unique IDs. Document rows and PDFs need not total 150. Investigate any unmatched evidence names before scoring. A filename match alone cannot verify content or page alignment. Stop if the PDFs are missing or appear to be tiny pointer files. Do not index the JSONL labels.

## 3. FinTabNet.c archives

Use the [corrected release](https://huggingface.co/datasets/bsmock/FinTabNet.c/tree/main). The [authors](https://huggingface.co/datasets/bsmock/FinTabNet.c/blob/main/README.md) describe changed cell structure and removed samples. The card lists CDLA-Permissive-2.0. Keep results separate from original IBM FinTabNet. Start with the smaller annotation archive.

```powershell
Set-Location "$root\fintabnet-c"
$ft = 'e5673a90b98d02c4832f9e836d72762f0e8933a0'
$base = "https://huggingface.co/datasets/bsmock/FinTabNet.c/resolve/$ft"
$a = 'FinTabNet.c-PDF_Annotations.tar.gz'
$b = 'FinTabNet.c-Structure.tar.gz'
curl.exe -fL --retry 3 -C - -o $a "$base/$a"
if ($LASTEXITCODE -ne 0) { throw 'Annotation download did not finish' }
```

Then download the structure archive in the same folder.

```powershell
curl.exe -fL --retry 3 -C - -o $b "$base/$b"
if ($LASTEXITCODE -ne 0) { throw 'Structure download did not finish' }
```

At the previous DocILE rate of about 275 KiB/s, allow around 15 minutes for [annotations, 255 MB](https://huggingface.co/datasets/bsmock/FinTabNet.c/blob/main/FinTabNet.c-PDF_Annotations.tar.gz) and 3 hours 8 minutes for [structure, 3.17 GB](https://huggingface.co/datasets/bsmock/FinTabNet.c/blob/main/FinTabNet.c-Structure.tar.gz). Hosts differ. Use curl's current rate and time remaining when available.

## 4. Verify both hashes before extracting

These are the published file SHA-256 values. Hugging Face also displays a different Xet identifier. The commands compare against SHA-256 and stop on mismatch.

```powershell
$expectedA = 'bc32348eb1e73a6a8207f41267eb1b5a81e6ef5b0ff79d656f53d5f2e36ce60f'
$expectedB = 'bde6a9443e08f6c94f8cf65fcd439d516131ede49c59ed2279959a8be3d0fbf6'
if ((Get-FileHash $a -Algorithm SHA256).Hash -ne $expectedA) { throw 'Annotation hash mismatch' }
if ((Get-FileHash $b -Algorithm SHA256).Hash -ne $expectedB) { throw 'Structure hash mismatch' }
'Both archive hashes match'
```

After both match, unpack each in a dedicated folder. Extraction of many small files can take tens of minutes. Use a second terminal to check disk activity if needed. Rerun extraction from verified archives after interruption.

```powershell
New-Item -ItemType Directory -Force -Path annotations, structure | Out-Null
tar.exe -xzf $a -C annotations
if ($LASTEXITCODE -ne 0) { throw 'Annotation extraction failed' }
tar.exe -xzf $b -C structure
if ($LASTEXITCODE -ne 0) { throw 'Structure extraction failed' }
Get-ChildItem .\annotations, .\structure -Recurse -File | Group-Object Extension | Select-Object Name, Count
```

Record counts by extension, archive hashes and source revisions privately. The PDF annotation archive contains labels in PDF coordinates. Check which source files are actually available before planning PDF parsing. See the [evaluation protocol](EXTERNAL.md) for pairing checks. Share only summary counts and error messages with credentials and signed links removed. Keep the archives until the checks pass.
