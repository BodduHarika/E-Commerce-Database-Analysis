# Power BI import kit
This is not a native PBIX file. The HTML/PNG in outputs is a rendered demo dashboard preview, not a screenshot of Power BI Desktop.
1. Open Power BI Desktop > Get Data > Text/CSV and select outputs/data.csv.
2. Name the table records, inspect data types and set numeric/date types appropriately. Alternatively adapt import.pq in Power Query Advanced Editor to your absolute path.
3. Create each measure in measures.dax separately with New measure.
4. Add card visuals for the measures and bar/line visuals with the same axes shown in the demo screenshot. Use the CSV columns as fields.
5. Save the report as a PBIX locally if required.
All records are synthetic. Do not treat the values as historical project or workplace data.
