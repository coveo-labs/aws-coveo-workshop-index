# Wikipedia to Coveo Indexer

A comprehensive tool for scraping Wikipedia content and indexing it into Coveo for enhanced search capabilities.

## Overview

This tool extracts content from multiple Wikimedia projects (Wikipedia, Wikibooks, Wikinews, Wikiquote) and processes it into structured documents with rich metadata for Coveo indexing. It supports batch processing, content chunking, and automatic field creation.

## Features

- **Multi-Project Support**: Scrapes from Wikipedia, Wikibooks, Wikinews, and Wikiquote
- **Multi-Language Support**: Configurable language support (English, French, German, etc.)
- **Scaled Content Generation**: Generate up to 10,000+ documents with enhanced coverage
- **Intelligent Content Processing**: Extracts and chunks content with proper metadata
- **Advanced Batch Processing**: Efficient upload to Coveo with retry logic and configurable delays
- **Custom Field Creation**: Automatically creates enhanced search fields in Coveo
- **Rich Metadata Extraction**: Categories, infoboxes, geographic data, and more
- **Flexible Configuration**: All settings configurable via environment variables
- **Enhanced Error Handling**: Robust retry mechanisms and detailed error reporting

## Data Sources & Scripts

| Source | Scraper Script | Output Folder | Push Script |
| --- | --- | --- | --- |
| Wikimedia Projects (Wikipedia, Wikibooks, Wikinews, Wikiquote, Wikidata) | `Source Indexers/wikimedia_to_coveo_indexer.py` | `output/wikimedia/` | `Push Scripts/push_wikimedia.py` or `Push Scripts/coveo_push_batch.py` |
| FTC Consumer Advice | `Source Indexers/ftc_indexer.py` | `output/ftc/` | `Push Scripts/push_ftc.py` |
| IRS Tax Guidance | `Source Indexers/irs_indexer.py` | `output/irs/` | `Push Scripts/push_irs.py` |
| FinCEN Advisories | `Source Indexers/fincen_indexer.py` | `output/fincen/` | `Push Scripts/push_fincen.py` |
| MyMoney.gov | `Source Indexers/mymoney_indexer.py` | `output/mymoney/` | `Push Scripts/push_mymoney.py` |
| Federal Reserve Education | `Source Indexers/frb_indexer.py` | `output/frb/` | `Push Scripts/push_frb.py` |
| OCC Consumer Protection | `Source Indexers/occ_indexer.py` | `output/occ/` | `Push Scripts/push_occ.py` |
| NCUA Consumer Assistance | `Source Indexers/ncua_indexer.py` | `output/ncua/` | `Push Scripts/push_ncua.py` |
| CFPB Consumer Finance | `Source Indexers/cfpb_indexer.py` | `output/cfpb/` | `Push Scripts/push_cfpb.py` |
| FDIC Consumer News | `Source Indexers/fdic_indexer.py` | `output/fdic/` | `Push Scripts/push_fdic.py` |
| Investor.gov | `Source Indexers/investor_gov_indexer.py` | `output/investor_gov/` | `Push Scripts/push_investor_gov.py` |

Each scraper emits Coveo-ready JSON batches. Run the matching `push_<source>.py` helper to upload that content into your Coveo organization.

## Prerequisites

- Python 3.7+
- Coveo organization with Push API access
- Required Python packages (see requirements.txt)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd wikiscrape-push-coveo
```

2. *(Optional but recommended)* Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\\Scripts\\Activate.ps1
```

3. Install required dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your actual Coveo credentials
   ```

## Configuration

### Environment Setup

1. **Copy the example configuration file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit the `.env` file** and replace all dummy values with your actual Coveo credentials and configuration.

### Required Configuration

Open your `.env` file and update these essential values:

```env
# Replace these with your actual Coveo credentials
COVEO_ORG_ID=your_actual_organization_id
WIKI_SOURCE_ID=your_actual_source_id  
COVEO_PUSH_API_KEY=your_actual_push_api_key
COVEO_ADMIN_API_KEY=your_actual_admin_api_key
```

### Optional Customization

The `.env.example` file includes comprehensive configuration options with sensible defaults. You can customize:

- **Content Selection**: Which Wikipedia categories and pages to scrape
- **Document Limits**: How many documents to fetch per project
- **Processing Settings**: Batch sizes, chunk sizes, output directories
- **Search Configuration**: Pipeline settings for testing (optional)

### Configuration Examples

The `.env.example` file includes several pre-configured examples:

- **Default**: Financial and business topics
- **Technology Focus**: AI, programming, tech companies
- **Science Focus**: Physics, chemistry, famous scientists
- **Testing Setup**: Smaller limits for quick testing

### Required Coveo Permissions

### API Key Permissions

Your API keys need the following permissions:
- **COVEO_PUSH_API_KEY**: Push API permissions to upload documents
- **COVEO_ADMIN_API_KEY**: Platform API permissions to create custom fields  
- **COVEO_SEARCH_API_KEY**: Search API permissions for testing (optional)

### Security Notes

- Never commit your `.env` file to version control
- The `.env.example` file is safe to commit (contains only dummy values)
- Use different API keys for different environments (dev/staging/prod)
- Regularly rotate your API keys for security
- A project-wide `.gitignore` already excludes `.env`, `output/`, `logs/`, virtual environments, and UI dependencies from Git

## Usage

### Step 1: Create Custom Fields (One-time setup)

Before indexing content, create the custom fields in Coveo. The quickest path is the bundled helper script:

```bash
python "Field Management/create_coveo_fields.py"
```

What the script does:
- Loads `COVEO_ORG_ID`, `COVEO_ADMIN_API_KEY`, `COVEO_PLATFORM_URL`, and `FIELDS_CONFIG_FILE` from `.env`
- Calls the Coveo Platform REST API to create each field defined in `fields_to_create.json`
- Prints the HTTP status plus any response payload for auditing

You only need to run this once per Coveo organization (or whenever you change the field definitions). See `Field Management/create_fields_instructions.md` if you prefer curl, PowerShell, or manual setup.

Fields created by the script:
- `project` - Wikimedia project type (wikipedia, wikibooks, wikinews, wikiquote, etc.)
- `documenttype` - Type of document (article, category, etc.)
- `categories` - Article categories
- `infobox_type` - Infobox classification
- `author` - Content author/contributor
- `coordinates` - Geographic coordinates
- `country` - Country information
- `language_links` - Available language versions

### Step 2: Scrape Content

Run the scraper scripts you need. Each one writes JSON batches into `output/<source>/`.

```bash
# Wikimedia (Wikipedia + sister projects)
python "Source Indexers/wikimedia_to_coveo_indexer.py"

# Finance and agency sources
python "Source Indexers/ftc_indexer.py"
python "Source Indexers/irs_indexer.py"
python "Source Indexers/fincen_indexer.py"
python "Source Indexers/mymoney_indexer.py"
python "Source Indexers/frb_indexer.py"
python "Source Indexers/occ_indexer.py"
python "Source Indexers/ncua_indexer.py"
python "Source Indexers/cfpb_indexer.py"
python "Source Indexers/fdic_indexer.py"
python "Source Indexers/investor_gov_indexer.py"

```

#### Configuration Options

Each scraper reads configuration from environment variables. Update `.env` to adjust limits, languages, or user agent settings:

```env
# Scaled-up document limits per project
MAX_WIKIPEDIA_PAGES=1200
MAX_WIKIBOOKS_PAGES=500
MAX_WIKINEWS_PAGES=400
MAX_WIKIQUOTE_PAGES=500
MAX_WIKIDATA_ENTITIES=300

# Multi-language support (comma-separated language codes)
PROJECT_LANGS=en,fr,de

# Content processing settings (smaller chunks = more granular content)
MAX_CHARS_PER_CHUNK=3500
TARGET_TOTAL=10000
BATCH_SIZE=100

# Upload configuration
FILE_GLOB=wikimedia_*.json
SLEEP_BETWEEN_BATCHES=0.25
RETRIES=3

# Expanded categories for broader coverage (comma-separated)
WIKIPEDIA_CATEGORIES=Category:Banking,Category:Payment systems,Category:Financial regulation,Category:Open_banking,Category:Digital_wallets,Category:Financial_technology
WIKIBOOKS_CATEGORIES=Category:Book:Economics,Category:Book:Statistics,Category:Subject:Business
WIKINEWS_CATEGORIES=Category:Business_and_economy,Category:Technology,Category:Finance,Category:Banking
WIKIQUOTE_PAGES=Warren_Buffett,Benjamin_Graham,Peter_Lynch,Ray_Dalio,George_Soros
```

### Step 3: Push Batches to Coveo

Use the companion `push_<source>.py` scripts to send the generated JSON to Coveo. Each helper wraps `common_push_lib.push_batches_for_source` with presets for the corresponding source.

```bash
# Wikimedia (scans output/wikimedia/*.json)
python "Push Scripts/push_wikimedia.py"

# Finance and agency sources
python "Push Scripts/push_ftc.py"
python "Push Scripts/push_irs.py"
python "Push Scripts/push_fincen.py"
python "Push Scripts/push_mymoney.py"
python "Push Scripts/push_frb.py"
python "Push Scripts/push_occ.py"
python "Push Scripts/push_ncua.py"
python "Push Scripts/push_cfpb.py"
python "Push Scripts/push_fdic.py"
python "Push Scripts/push_investor_gov.py"

```

Tips:
- Set `DEBUG_PUSH=1` to print detailed request/response logs, including any error payloads returned by Coveo.
- Ensure the matching `*_SOURCE_ID` and `*_PUSH_API_KEY` values are present in `.env` before running a push script.
- Coveo may return `412 Precondition Failed` if an upload uses an expired file container; just rerun the push command to request a fresh container.

### Step 4: (Optional) Launch the UI Prototype

The React demo UI in `ui/client` can be used to spot-check indexed content. Configure the required Search API keys in `.env`, then run:

```bash
cd ui/client
npm install
npm start
```

## Deployment Checklist

1. **Environment** – Activate the virtual environment and confirm dependencies are installed.
2. **Configuration** – Ensure `.env` includes the Coveo org ID plus each source ID/API key you plan to use.
3. **Fields** – Run `python "Field Management/create_coveo_fields.py"` (or follow `Field Management/create_fields_instructions.md`) once per Coveo organization.
4. **Scrape** – Execute the necessary `*_indexer.py` scripts; verify batches appear under `output/<source>/`.
5. **Push** – Run the matching `push_<source>.py` scripts. Use `DEBUG_PUSH=1` for verbose diagnostics when needed.
6. **Validate** – Monitor the Coveo Push dashboard and spot-check results with the demo UI or Search API.

## File Structure

```
├── Common Libraries/                # Shared libraries used by scrapers and push scripts
│   ├── common_scraper_lib.py
│   └── common_push_lib.py
├── Field Management/                # Coveo custom field helpers and docs
│   ├── create_coveo_fields.py
│   ├── create_fields_one_by_one.py
│   ├── create_fields_instructions.md
│   └── fields_to_create.json
├── Push Scripts/                    # Helper scripts that upload batches to Coveo
│   ├── coveo_push_batch.py
│   ├── push_wikimedia.py
│   ├── push_ftc.py
│   ├── push_irs.py
│   └── ...
├── Source Indexers/                 # Scrapers for each supported source
│   ├── wikimedia_to_coveo_indexer.py
│   ├── ftc_indexer.py
│   ├── irs_indexer.py
│   └── ...
├── requirements.txt                 # Python dependencies
├── output/                          # Generated JSON batches (Git ignored)
├── ui/                              # Optional search UI prototype
└── README.md                        # This file
```

**Note**: The `.env` file is created by you from `.env.example` and should never be committed to version control.

## Key Components

### wikimedia_to_coveo_indexer.py
- Scrapes content from Wikimedia APIs
- Processes and chunks content
- Extracts metadata (categories, infoboxes, coordinates)
- Generates structured documents for Coveo

### coveo_push_batch.py
- Handles batch uploads to Coveo Push API
- Implements retry logic and error handling
- Manages document formatting and field mapping
- Provides upload progress tracking
- Serves as the foundation for `push_<source>.py` helpers, which simply specify the output directory and credentials for each data source

### push_<source>.py helpers
- Provide one-line entry points for pushing a specific source
- Each script calls `common_push_lib.push_batches_for_source` with a predefined file glob and environment variable names
- Include validation and logging consistent with the shared push library

### create_coveo_fields.py
- Creates custom fields in Coveo organization
- Configures field types and faceting options
- Sets up enhanced search capabilities

## Document Structure

Each indexed document includes enhanced metadata and structure:

```json
{
  "title": "Article Title",
  "body": "Chunked article content...",
  "clickableuri": "https://en.wikipedia.org/wiki/Article_Title",
  "permanentid": "wikipedia:en:12345:latest",
  "project": "wikipedia",
  "documenttype": "article",
  "language": "en",
  "categories": ["Category1", "Category2"],
  "infobox_type": "person",
  "has_image": "true",
  "images": ["https://upload.wikimedia.org/..."],
  "geo_lat": 40.7128,
  "geo_lon": -74.0060,
  "summary": "Brief article description...",
  "license": "CC BY-SA 4.0",
  "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
  "wikidata_id": "Q12345",
  "filetype": "html",
  "author": "wikipedia"
}
```

### Section Documents

For granular content access, section documents are also created:

```json
{
  "title": "Article Title — Section Heading",
  "parent_id": "wikipedia:en:12345:latest",
  "section_heading": "Section Heading",
  "clickableuri": "https://en.wikipedia.org/wiki/Article_Title#section-anchor",
  "permanentid": "wikipedia:en:12345:latest#section-anchor",
  "body": "Section content chunk...",
  "position": 1,
  "documenttype": "article_section",
  "project": "wikipedia",
  "language": "en"
}
```

## Monitoring and Logging

The enhanced indexer provides comprehensive logging and monitoring:

### Progress Tracking
- **Language-by-language progress**: Shows processing for each configured language
- **Project-by-project counts**: Documents processed per Wikimedia project
- **Real-time statistics**: Parent documents vs. section documents generated
- **Batch processing status**: Upload progress and success rates

### Enhanced Error Handling
- **Automatic retries**: Configurable retry attempts for failed API calls
- **Graceful degradation**: Continues processing if individual pages fail
- **Detailed error reporting**: Specific failure reasons and suggested fixes
- **Rate limiting compliance**: Built-in delays to respect API limits

### Performance Metrics
- **Processing speed**: Documents per minute across all projects
- **API response times**: Monitoring for performance bottlenecks
- **Memory usage**: Efficient batch processing to minimize resource usage
- **Upload efficiency**: Batch upload success rates and timing

## Environment Variables Reference

### Required Variables

These variables must be set in your `.env` file:

| Variable | Description | Example |
|----------|-------------|---------|
| `COVEO_ORG_ID` | Your Coveo organization ID | `myorg123` |
| `WIKI_SOURCE_ID` | Push source ID for indexing | `myorg123-abc123def456` |
| `COVEO_PUSH_API_KEY` | API key with Push permissions | `xxabc123-def4-5678-9012-abc123def456` |
| `COVEO_ADMIN_API_KEY` | API key with Platform permissions | `xxdef456-abc1-2345-6789-def456abc123` |

Additional sources follow the same pattern: define `<SOURCE>_SOURCE_ID` and `<SOURCE>_PUSH_API_KEY` (for example, `FTC_SOURCE_ID` / `FTC_PUSH_API_KEY`, `IRS_SOURCE_ID` / `IRS_PUSH_API_KEY`, etc.).

### Enhanced Configuration Variables

These have sensible defaults but can be customized for scaled content generation:

| Variable | Default | Description |
|----------|---------|-------------|
| `COVEO_PLATFORM_URL` | `https://platform.cloud.coveo.com` | Coveo platform URL |
| `COVEO_REGION_HOST` | `api.cloud.coveo.com` | Coveo API region host |
| `OUTPUT_DIR` | `output` | Directory for generated JSON files |
| `BATCH_SIZE` | `100` | Documents per batch file |
| `TARGET_TOTAL` | `10000` | Maximum total documents (scaled up) |
| `MAX_CHARS_PER_CHUNK` | `3500` | Characters per content chunk (smaller for more granular content) |
| `PROJECT_LANGS` | `en` | Languages to scrape (comma-separated: en,fr,de) |
| `FILE_GLOB` | `wikimedia_*.json` | Pattern for batch files |
| `SLEEP_BETWEEN_BATCHES` | `0.25` | Seconds to wait between batch uploads |
| `RETRIES` | `3` | Number of retry attempts for failed API calls |
| `USER_AGENT` | `Coveo-Demo-Indexer/3.0` | HTTP user agent for API requests |
| `DEBUG_PUSH` | *(unset)* | Set to `1` to enable verbose logging for push scripts |

## Troubleshooting

### Common Issues

1. **API Rate Limiting**
   - The scraper includes built-in delays between requests
   - Adjust `time.sleep()` values if needed

2. **Large Content Handling**
   - Content is automatically chunked to fit Coveo limits
   - Adjust `MAX_CHUNK_SIZE` for different chunk sizes

3. **Field Creation Errors**
   - Ensure your API key has Platform API permissions
   - Check that field names don't conflict with existing fields

4. **Upload Failures**
   - Check your source ID and API permissions
   - Verify network connectivity to Coveo platform
   - Set `DEBUG_PUSH=1` to log the full HTTP response body
   - For `412 Precondition Failed`, rerun the push to request a fresh file container

5. **No Batch Files Found**
   - Confirm the scraper finished successfully and saved files under `output/<source>/`
   - Validate that the `file_glob` in the push helper matches the filenames on disk
   - Clean out stale output files if they reference outdated document structures

### Performance Optimization

- **Batch Size**: Configurable via `BATCH_SIZE` environment variable (default: 100 documents)
- **Upload Delays**: Adjust `SLEEP_BETWEEN_BATCHES` to balance speed vs. API limits
- **Retry Logic**: Configure `RETRIES` for robust error handling
- **Content Chunking**: Smaller `MAX_CHARS_PER_CHUNK` creates more granular, searchable content
- **Language Scaling**: Add multiple languages via `PROJECT_LANGS` for broader coverage
- **Category Expansion**: Extend category lists for more comprehensive content collection

## API Limits and Considerations

- **Coveo Push API**: 256MB per batch, 5MB per document
- **Wikipedia API**: Rate limited, includes delays between requests
- **Content Size**: Large articles are automatically chunked
- **Field Limits**: Maximum 5 additional fields for passage retrieval

## Advanced Configuration

All configuration is now handled through environment variables in the `.env` file. This makes the tool more flexible and secure by avoiding hardcoded values.

### Environment Variable Categories

The `.env.example` file organizes configuration into logical sections:

1. **🔧 Indexing Configuration**
   - API credentials and platform settings
   - Scraping behavior and document limits
   - Content processing parameters
   - Field creation settings

2. **🔍 Search Configuration** (Optional)
   - Search API credentials for testing
   - Pipeline and hub configuration
   - AI answer settings

3. **📝 Example Configurations**
   - Technology-focused topics
   - Science-focused topics
   - Testing setup with smaller limits

### Customizing Content Selection

The `.env.example` file includes several content selection examples. To scrape different topics:

1. **Use provided examples**: Uncomment one of the example configurations
2. **Create custom selection**: Update the category and page lists:

```env
# Custom categories (comma-separated, no spaces around commas)
WIKIPEDIA_CATEGORIES=Category:Your_Topic,Category:Another_Topic
WIKIQUOTE_PAGES=Person_Name,Another_Person
```

### Multi-Language Configuration

Enable multi-language scraping by setting the `PROJECT_LANGS` variable:

```env
# Single language (default)
PROJECT_LANGS=en

# Multiple languages (comma-separated, no spaces)
PROJECT_LANGS=en,fr,de,es

# Supported languages: en, fr, de, es, it, pt, ru, ja, zh, ar, etc.
```

### Performance Tuning

Adjust these variables in your `.env` file for optimal performance:

```env
# For maximum content generation (higher resource usage)
TARGET_TOTAL=15000
MAX_WIKIPEDIA_PAGES=2000
BATCH_SIZE=200
RETRIES=5

# For faster processing with moderate content
TARGET_TOTAL=5000
MAX_CHARS_PER_CHUNK=2500
SLEEP_BETWEEN_BATCHES=0.1

# For lower resource usage (testing/development)
TARGET_TOTAL=1000
MAX_WIKIPEDIA_PAGES=100
BATCH_SIZE=50
PROJECT_LANGS=en
```

### Content Scope Configuration

Customize what content to scrape by modifying category lists:

```env
# Technology focus
WIKIPEDIA_CATEGORIES=Category:Artificial_intelligence,Category:Machine_learning,Category:Computer_science
WIKINEWS_CATEGORIES=Category:Technology,Category:Computing,Category:Software

# Business focus  
WIKIPEDIA_CATEGORIES=Category:Banking,Category:Finance,Category:Business
WIKINEWS_CATEGORIES=Category:Business_and_economy,Category:Finance

# Science focus
WIKIPEDIA_CATEGORIES=Category:Physics,Category:Chemistry,Category:Biology
WIKIQUOTE_PAGES=Albert_Einstein,Marie_Curie,Stephen_Hawking
```

## Support

For issues related to:
- **Coveo API**: Check Coveo documentation and support
- **Wikipedia API**: Refer to MediaWiki API documentation
- **This Tool**: Create an issue in this repository

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Changelog

### v3.0.0 (Latest)
- **Multi-language support**: Scrape content in multiple languages simultaneously
- **Scaled content generation**: Increased default limits for 10,000+ documents
- **Enhanced error handling**: Configurable retry logic and robust API error management
- **Flexible batch processing**: Configurable upload delays and file patterns
- **Expanded content coverage**: More categories and pages per project
- **Granular content chunking**: Smaller chunks for more precise search results
- **Environment-driven configuration**: All settings via environment variables

### v1.0.0
- Initial release with multi-project support
- Batch processing and error handling
- Custom field creation
- Comprehensive logging and monitoring