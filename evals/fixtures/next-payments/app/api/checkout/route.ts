import { MercadoPagoConfig, Preference } from "mercadopago";
const mp = new MercadoPagoConfig({ accessToken: process.env.MP_ACCESS_TOKEN! });
export async function POST(req: Request) {
  const { planId, userId } = await req.json();
  const pref = await new Preference(mp).create({ body: { items: [{ id: planId, title: planId, quantity: 1, unit_price: 49.9 }], external_reference: userId } });
  return Response.json({ init_point: pref.init_point });
}
