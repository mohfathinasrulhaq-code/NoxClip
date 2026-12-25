import type { Config } from "tailwindcss";

const config: Config = {
    darkMode: "class",
    content: [
        "./pages/**/*.{js,ts,jsx,tsx,mdx}",
        "./components/**/*.{js,ts,jsx,tsx,mdx}",
        "./app/**/*.{js,ts,jsx,tsx,mdx}",
    ],
    theme: {
        extend: {
            colors: {
                primary: "#f97316",
                "accent-purple": "#ef4444",
                "accent-orange": "#f97316",
                "bg-dark": "#000000",
            },
            fontFamily: {
                display: ["Space Grotesk", "sans-serif"],
            },
        },
    },
    plugins: [],
};
export default config;
