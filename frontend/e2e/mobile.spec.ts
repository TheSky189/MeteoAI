import {test,expect} from "@playwright/test";
test("mobile search and navigation fit narrow viewport",async({page})=>{
 await page.setViewportSize({width:360,height:800});
 await page.route("**/weather-api/**",route=>route.fulfill({status:502,body:"{}"}));
 await page.goto("/");
 await expect(page.locator("form.search")).toBeVisible();
 await expect(page.locator("nav.app-nav")).toBeVisible();
 const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth);
 expect(overflow).toBe(false);
});
