import type { NextConfig } from "next";
const config: NextConfig = {
  poweredByHeader:false,
  async headers(){return [{source:'/:path*',headers:[{key:'X-Content-Type-Options',value:'nosniff'},{key:'Referrer-Policy',value:'strict-origin-when-cross-origin'},{key:'X-Frame-Options',value:'DENY'},{key:'Permissions-Policy',value:'geolocation=(self), camera=(), microphone=()'}]}]},
  async rewrites() {
    return [{ source: "/weather-api/:path*", destination: (process.env.BACKEND_URL || "http://127.0.0.1:8000") + "/api/v1/:path*" }];
  }
};
export default config;
