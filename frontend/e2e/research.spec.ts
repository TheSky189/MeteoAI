import {test,expect} from "@playwright/test";
test("archived research targets",async({page})=>{
 await page.goto("/research");
 await page.getByRole("combobox").selectOption("en");
 await expect(page.getByRole("heading",{name:"Weather research"})).toBeVisible();
 await page.getByRole("button",{name:"Rain probability"}).click();
 await expect(page.getByRole("heading",{name:"Mean across horizons · Brier"})).toBeVisible();
 await expect(page.locator("tbody tr")).toHaveCount(14);
 await expect(page.getByRole("heading",{name:"Calibration and uncertainty"})).toBeVisible();
});
