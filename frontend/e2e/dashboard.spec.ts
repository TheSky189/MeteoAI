import {test,expect} from "@playwright/test";
test("language and favorites persist; forecast errors are visible",async({page})=>{
 await page.route("**/weather-api/forecast?*",r=>r.fulfill({status:502,contentType:"application/json",body:"{}"}));
 await page.route("**/weather-api/ai/status",r=>r.fulfill({json:{configured:false}}));
 await page.goto("/");
 await expect(page.getByRole("alert")).toContainText("No se pudo obtener");
 await page.getByRole("combobox").selectOption("zh");
 await expect(page.getByRole("heading",{name:"用数据了解天气"})).toBeVisible();
 await page.getByRole("button",{name:"收藏当前城市"}).click();
 await page.reload();
 await expect(page.getByRole("button",{name:"取消收藏"})).toBeVisible();
 await expect(page.getByRole("heading",{name:"用数据了解天气"})).toBeVisible();
});
