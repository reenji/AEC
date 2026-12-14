export const prerender = false;

let views = 0;

export function GET() {
  views += 1;
  return new Response(JSON.stringify({ views }));
}
