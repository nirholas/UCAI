import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { Providers } from "@/components/providers";
import { Toaster } from "@/components/ui/sonner";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "UCAI web builder: generate MCP servers from smart contracts",
  description: "The UCAI web builder turns a verified smart contract address into a ready-to-run Python MCP server so Claude and other AI agents can read and call EVM contracts. Includes a security scanner and six multi-contract templates.",
  keywords: [
    "MCP",
    "Model Context Protocol",
    "Claude",
    "AI",
    "smart contracts",
    "Ethereum",
    "blockchain",
    "Web3",
    "DeFi",
    "NFT",
    "security scanner",
    "ABI",
    "vibe coding",
    "AI coding assistant",
    "crypto tools",
    "UCAI",
    "contract analyzer",
    "rug pull detector",
  ],
  authors: [{ name: "UCAI", url: "https://github.com/nirholas/UCAI" }],
  creator: "UCAI",
  publisher: "UCAI",
  metadataBase: new URL("https://mcp.ucai.tech"),
  alternates: {
    canonical: "/",
  },
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://mcp.ucai.tech",
    siteName: "UCAI",
    title: "UCAI web builder: generate MCP servers from smart contracts",
    description: "Paste a contract address, get a Python MCP server for Claude. Includes a security scanner with 29 risk checks.",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "UCAI web builder: MCP server builder for smart contracts",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "UCAI web builder: generate MCP servers from smart contracts",
    description: "Paste a contract address, get a Python MCP server for Claude. Includes a security scanner.",
    creator: "@ucai_tech",
    images: ["/og-image.png"],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  icons: {
    icon: [
      { url: "/favicon.ico" },
      { url: "/favicon-32x32.png", sizes: "32x32", type: "image/png" },
    ],
    apple: "/apple-touch-icon.png",
  },
  manifest: "/site.webmanifest",
  category: "technology",
};

// JSON-LD structured data for rich search results
const jsonLd = {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  name: "UCAI",
  alternateName: "Universal Contract AI Interface",
  description: "Generate Python MCP servers from verified EVM smart contracts so Claude and other AI agents can read and call them. Includes a security scanner.",
  url: "https://mcp.ucai.tech",
  applicationCategory: "DeveloperApplication",
  operatingSystem: "Any",
  offers: {
    "@type": "Offer",
    price: "0",
    priceCurrency: "USD",
  },
  author: {
    "@type": "Organization",
    name: "UCAI",
    url: "https://github.com/nirholas/UCAI",
  },
  keywords: "MCP, Model Context Protocol, Claude, AI, smart contracts, Ethereum, blockchain, Web3, vibe coding",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </head>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased min-h-screen`}
      >
        <Providers>
          {children}
          <Toaster richColors position="bottom-right" />
        </Providers>
      </body>
    </html>
  );
}
