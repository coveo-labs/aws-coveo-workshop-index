# Creating Coveo Fields

## Option 1: Using the Python script (Recommended)

1. Prepare your environment:
   - Copy `.env.example` to `.env` and fill in at least `COVEO_ORG_ID` and `COVEO_ADMIN_API_KEY`
   - (Optional) Change `FIELDS_CONFIG_FILE` if you keep custom field definitions elsewhere
   - Install dependencies with `pip install -r requirements.txt` (includes `requests` and `python-dotenv`)

2. Run the helper script:

   ```bash
   python "Field Management/create_coveo_fields.py"
   ```

   The script reads the field JSON (default `fields_to_create.json`) and issues a POST request to the Coveo Platform API. You will see the HTTP status and response body, which lists any fields that were created or already existed.

3. Verify in the Coveo Administration Console under **Content & Results > Fields**. The operation is idempotent, so rerunning the script is safe if you need to confirm the setup or if some fields fail on the first attempt.

## Option 2: Using curl command (requires admin API key)

You need an API key with administrative privileges. Replace `<ORG_ID>` and `<ADMIN_API_KEY>` with your actual values:

```bash
curl -X POST "https://platform.cloud.coveo.com/rest/organizations/<ORG_ID>/indexes/fields/batch/create" \
   -H "Authorization: Bearer <ADMIN_API_KEY>" \
   -H "Content-Type: application/json" \
   -d @"Field Management/fields_to_create.json"
```

## Option 3: Manual creation in Coveo Administration Console

1. Go to the Coveo Administration Console
2. Navigate to **Content & Results** > **Fields**
3. Click **Add Field** for each field below:

### Fields to create (13 total):

1. **project**
   - Type: String
   - Facet: Yes
   - Multi-value facet: No
   - Include in query: Yes
   - Include in results: Yes
   - Merge with lexicon: Yes
   - Description: Wiki project (wikipedia, wikibooks, wikinews, wikiquote, wikidata)

2. **documenttype**
   - Type: String
   - Facet: Yes
   - Multi-value facet: No
   - Include in query: Yes
   - Include in results: Yes
   - Description: Logical type of page: Article, Section, Book, News, Quote, Entity

3. **categories**
   - Type: String
   - Facet: No
   - Multi-value facet: Yes
   - Multi-value facet tokenizers: ;
   - Include in query: Yes
   - Include in results: Yes
   - Description: Non-hidden page categories

4. **infobox_type**
   - Type: String
   - Facet: Yes
   - Multi-value facet: No
   - Include in query: Yes
   - Include in results: Yes
   - Description: Caption/heading of the page infobox (if any)

5. **has_image**
   - Type: String
   - Facet: Yes
   - Multi-value facet: No
   - Include in query: Yes
   - Include in results: Yes
   - Description: Whether the page has at least one image

6. **geo_lat**
   - Type: Double
   - Facet: No
   - Multi-value facet: No
   - Include in results: Yes
   - Description: Latitude from page summary coordinates

7. **geo_lon**
   - Type: Double
   - Facet: No
   - Multi-value facet: No
   - Include in results: Yes
   - Description: Longitude from page summary coordinates

8. **language**
   - Type: String
   - Facet: Yes
   - Include in query: Yes
   - Include in results: Yes
   - Description: Language code of the page (e.g., en)

9. **section_heading**
   - Type: String
   - Facet: No
   - Multi-value facet: No
   - Include in query: Yes
   - Include in results: Yes
   - Merge with lexicon: Yes
   - Description: Heading for section items

10. **parent_id**
    - Type: String
    - Facet: No
    - Multi-value facet: No
    - Include in query: Yes
    - Include in results: Yes
    - Description: Permanent id of the parent page for section items

11. **position**
    - Type: Long (64-bit)
    - Facet: No
    - Multi-value facet: No
    - Include in results: Yes
    - Description: Section order within the parent page

12. **summary**
    - Type: String
    - Facet: No
    - Multi-value facet: No
    - Include in query: Yes
    - Include in results: Yes
    - Merge with lexicon: Yes
    - Description: Short description or extract

13. **images**
    - Type: String
    - Facet: No
    - Multi-value facet: No
    - Include in results: Yes
    - Description: Image URLs (lead/thumbnail)

## Option 4: PowerShell command (Windows)

If you have an admin API key, you can use this PowerShell command:

```powershell
$headers = @{
    "Authorization" = "Bearer <ADMIN_API_KEY>"
    "Content-Type" = "application/json"
}

$body = Get-Content "fields_to_create.json" -Raw

Invoke-RestMethod -Uri "https://platform.cloud.coveo.com/rest/organizations/<ORG_ID>/indexes/fields/batch/create" -Method POST -Headers $headers -Body $body
```

Replace `<ADMIN_API_KEY>` and `<ORG_ID>` with your actual values.

## Field Summary

The 13 custom fields provide enhanced search and faceting capabilities:

### Faceted Fields (for filtering):
- **project**: Filter by Wiki project type
- **documenttype**: Filter by content type (article, section, etc.)
- **infobox_type**: Filter by infobox type (person, place, etc.)
- **has_image**: Filter content with/without images
- **language**: Filter by language code

### Multi-value Fields:
- **categories**: Multiple categories per document (tokenized by semicolon)

### Geographic Fields:
- **geo_lat** / **geo_lon**: Coordinate data for location-based content

### Structural Fields:
- **section_heading**: Section titles within articles
- **parent_id**: Links sections to their parent articles
- **position**: Section ordering within articles

### Content Enhancement:
- **summary**: Short descriptions for better snippets
- **images**: Image URLs for rich results

## API Key Requirements

- **Push API Key**: Only for pushing documents to sources
- **Search API Key**: Only for searching/querying  
- **Admin API Key**: Required for administrative operations like creating fields

You'll need to create an Admin API key in the Coveo Administration Console under **Settings** > **API Keys**.

## Verification

After creating fields, you can verify them in the Coveo Administration Console:
1. Go to **Content & Results** > **Fields**
2. Search for the field names to confirm they were created
3. Check that faceting and other options are configured correctly