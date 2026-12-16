# Public template probe

Run from this directory:

```bash
python scripts/probe_public_templates.py
```

The script downloads the official EPA FY24-25 P2 grant reporting workbook and the CDC PS23-0011 Performance Measures Guidance v2.0 PDF. It records source URL, HTTP status, content type, last-modified header, byte size, SHA-256, workbook sheet structure or PDF text previews, and FieldWeave extraction output in public-template-probe/manifest.json.

The EPA workbook is a blank reporting template; the CDC file is public program guidance containing indicator definitions. No completed grantee reports, client records, personal data, or API credentials are downloaded or used.

The official templates may be updated in place. Each run therefore records the exact SHA-256 hash and retrieval timestamp. Do not compare results from different hashes as if they were the same source revision.
