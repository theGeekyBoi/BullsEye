import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const root = "data_local/news_backfill";
const out = "C:/Users/ado19/Documents/Codex/2026-10-11/rea/outputs/01a12c48-4d7e-7252-ae69-2805ec268c94";
const data = JSON.parse(await fs.readFile(path.join(root, "workbook_data.json"), "utf8"));
const workbook = Workbook.create();
const summary = workbook.worksheets.add("Coverage");
const detail = workbook.worksheets.add("Ticker months");
for (const sheet of [summary, detail]) sheet.showGridLines = false;
function header(range) {
  range.format.fill = "#16324A";
  range.format.font = {name:"Arial",bold:true,color:"#FFFFFF",size:10};
  range.format.wrapText = true;
  range.format.verticalAlignment = "center";
  range.format.rowHeight = 30;
}
function widths(sheet, values) {
  values.forEach((value,i)=>sheet.getRangeByIndexes(0,i,1,1).format.columnWidthPx=value);
}
const issuer = new Map(data.news_and_issuer.map(row=>[row.ticker+"/"+row.month,row]));
const status = {outside_project_grid:"Outside price grid",has_supplement_for_some_days:"Some days recovered",no_eligible_supplement_found:"Still missing"};
const rows = data.news_only.map(row=>{
  const expanded=issuer.get(row.ticker+"/"+row.month);
  return [row.ticker,row.month,Number(row.month.slice(0,4)),row.coverage,row.project_company_days,row.new_story_links,
          row.days_with_supplement,row.days_with_archived_body,expanded.days_with_supplement-row.days_with_supplement,
          status[row.backfill_status],status[expanded.backfill_status]];
});
detail.getRange("A1:K1").values=[["Ticker","Month","Year","Original coverage","Project days","New story links","Days with news","Days with article body","Extra days with releases","News status","News + releases status"]];
detail.getRangeByIndexes(1,0,rows.length,11).values=rows;
detail.getRange("A2:K953").format.font={name:"Arial",size:10,color:"#16324A"};
detail.getRange("E2:I953").setNumberFormat("#,##0");
detail.getRange("A2:K953").format.rowHeight=16;
const table=detail.tables.add("A1:K953",true,"TickerMonths");
table.style="TableStyleLight9";
header(detail.getRange("A1:K1"));
widths(detail,[65,78,62,115,86,101,103,111,112,148,162]);
detail.freezePanes.freezeRows(1);
summary.getRange("A2").values=[["BullsEye news gap recovery"]];
summary.getRange("A2").format.font={name:"Arial",size:15,bold:true,color:"#16324A"};
summary.getRange("A3").values=[["January 2020–December 2023 · requested company-months"]];
summary.getRange("A3").format.font={name:"Arial",size:10,italic:true,color:"#52667A"};
summary.getRange("A5:H5").values=[["Year","Requested months","Outside price grid","Months with news","Months still missing","Days with news","Extra days with releases","Months still missing with releases"]];
header(summary.getRange("A5:H5"));
summary.getRange("A6:A9").values=[[2020],[2021],[2022],[2023]];
const dataRange = "'Ticker months'!";
for (let i=6;i<=9;i++) {
  const y=dataRange+"$C$2:$C$953", s=dataRange+"$J$2:$J$953", t=dataRange+"$K$2:$K$953";
  summary.getRange("B"+i+":H"+i).formulas=[[
    `=COUNTIF(${y},A${i})`,`=COUNTIFS(${y},A${i},${s},"Outside price grid")`,
    `=COUNTIFS(${y},A${i},${s},"Some days recovered")`,`=COUNTIFS(${y},A${i},${s},"Still missing")`,
    `=SUMIF(${y},A${i},${dataRange}$G$2:$G$953)`,`=SUMIF(${y},A${i},${dataRange}$I$2:$I$953)`,
    `=COUNTIFS(${y},A${i},${t},"Still missing")`
  ]];
}
summary.getRange("A10").values=[["Total"]];
summary.getRange("B10:H10").formulas=[["B","C","D","E","F","G","H"].map(c=>`=SUM(${c}6:${c}9)`)];
summary.getRange("A6:H10").format.font={name:"Arial",size:10,color:"#16324A"};
summary.getRange("A6:H10").format.rowHeight=20;
summary.getRange("B6:H10").setNumberFormat("#,##0");
summary.getRange("A10:H10").format.fill="#DDE9F2";
summary.getRange("A10:H10").format.font={name:"Arial",size:10,bold:true,color:"#16324A"};
summary.getRange("A12").values=[["A recovered month has at least one prediction day with added text."]];
summary.getRange("A13").values=[["The optional release counts include Linde and RTX issuer material."]];
summary.getRange("A12:A13").format.font={name:"Arial",size:10,color:"#52667A"};
widths(summary,[78,110,110,115,126,110,132,162]);
workbook.recalculate();
const check=summary.getRange("B10:H10").values[0];
if (JSON.stringify(check)!==JSON.stringify([952,31,522,399,5707,1072,318])) throw new Error(JSON.stringify(check));
console.log(await workbook.inspect({kind:"table",range:"Coverage!A5:H10",tableMaxRows:6,tableMaxCols:8,include:"values"}));
const errors=await workbook.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!",options:{useRegex:true,maxResults:20}});
console.log(errors.ndjson);
for (const [sheet,range,name] of [[summary,"A1:H14","summary_preview.png"],[detail,"A1:K10","tracker_preview.png"]]) {
  const preview=await workbook.render({sheetName:sheet.name,range,scale:1});
  await fs.writeFile(path.join(root,name),new Uint8Array(await preview.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(workbook);
await file.save(path.join(out,"BullsEye_News_Gap_Tracker.xlsx"));
