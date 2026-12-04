const url = "https://raw.githubusercontent.com/aalsiyodha/sansad-data/main/data/catalog.json";
const response = await fetch(url);
if (!response.ok) throw new Error("Catalog unavailable");
const {datasets} = await response.json();
console.table(datasets.map(({id,format,records,status}) => ({id,format,records,status})));
