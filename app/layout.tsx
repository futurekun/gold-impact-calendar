import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import './globals.css';

const geistSans = Geist({
  variable: '--font-geist-sans',
  subsets: ['latin'],
});

const geistMono = Geist_Mono({
  variable: '--font-geist-mono',
  subsets: ['latin'],
});

export const metadata: Metadata = {
  title: '黄金事件雷达｜Gold Impact Radar',
  description: '用COMEX黄金期货分钟价格筛选重大事件，只提醒历史冲击达到常态2倍以上的风险窗口。',
  openGraph: {
    title: '黄金事件雷达｜Gold Impact Radar',
    description: '过滤噪声，只留重点。一个价格验证驱动的黄金核心事件日历。',
    images: [{ url: '/og.png', width: 1672, height: 941, alt: '黄金事件雷达' }],
  },
  twitter: {
    card: 'summary_large_image',
    title: '黄金事件雷达｜Gold Impact Radar',
    description: '过滤噪声，只留重点。一个价格验证驱动的黄金核心事件日历。',
    images: ['/og.png'],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body className={`${geistSans.variable} ${geistMono.variable}`}>
        {children}
      </body>
    </html>
  );
}
