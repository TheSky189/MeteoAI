import {test,expect} from "@playwright/test";
test("language and favorites persist; forecast errors are visible",async({page})=>{
 await page.route("**/weather-api/forecast?*",r=>r.fulfill({status:502,contentType:"application/json",body:"{}"}));
 await page.route("**/weather-api/ai/status",r=>r.fulfill({json:{configured:false}}));
 await page.goto("/");
 await expect(page.getByRole("alert").filter({hasText:"No se pudo obtener"})).toContainText("No se pudo obtener");
 await page.getByRole("combobox").selectOption("zh");
 await expect(page.getByRole("heading",{name:"用数据了解天气"})).toBeVisible();
 await page.getByRole("button",{name:"收藏当前城市"}).click();
 await page.reload();
 await expect(page.getByRole("button",{name:"取消收藏"})).toBeVisible();
 await expect(page.getByRole("heading",{name:"用数据了解天气"})).toBeVisible();
});

test("successful forecast, chart, horizon and AI fallback",async({page})=>{
 await page.route("**/weather-api/forecast?*",r=>{
 const days=Number(new URL(r.request().url()).searchParams.get("days")||7);
 const time=Array.from({length:days},(_,i)=>"2026-01-"+String(i+1).padStart(2,"0"));
 const values=(v:number)=>time.map(()=>v);
 return r.fulfill({json:{source:"Open-Meteo",retrieved_at:"2026-01-01T10:00:00Z",data:{timezone:"Europe/Madrid",current:{time:"2026-01-01T10:00",temperature_2m:16,weather_code:0},daily:{time,temperature_2m_max:values(18),temperature_2m_min:values(8),precipitation_probability_max:values(20),weather_code:values(0)},hourly:{time:["2026-01-01T11:00","2026-01-01T12:00"],temperature_2m:[16,17],precipitation_probability:[20,30],weather_code:[0,1]}}}});
 });
 await page.route("**/weather-api/ai/status",r=>r.fulfill({json:{configured:false}}));
 await page.route("**/weather-api/ai/location?*",r=>r.fulfill({status:404,json:{detail:"No configured station"}}));
 await page.goto("/");
 await expect(page.locator(".reading strong")).toHaveText("16°");
 await page.getByRole("button",{name:"14 días",exact:true}).click();
 await expect(page.locator(".daily .day")).toHaveCount(14);
 await page.getByRole("button",{name:"Probabilidad de lluvia",exact:true}).click();
 await expect(page.getByRole("slider")).toBeVisible();
 await page.getByRole("button",{name:"Consultar modelo local"}).click();
 await expect(page.getByText("Sin modelo validado para esta ubicación")).toBeVisible();
});
