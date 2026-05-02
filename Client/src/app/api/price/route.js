import { exec } from 'child_process';
import { promisify } from 'util';
import path from 'path';

const execAsync = promisify(exec);

export async function GET(request) {
  const { searchParams } = new URL(request.url);
  const symbol = searchParams.get('symbol') || 'BTCUSDT';

  try {
    // Run the Python CLI from the parent directory
    const { stdout, stderr } = await execAsync(`python3 cli.py price ${symbol}`, {
      cwd: path.resolve(process.cwd(), '..'),
    });

    if (stderr) {
      console.error('Stderr:', stderr);
    }

    // Parse the stdout to find the price
    // The CLI outputs: "│ BTCUSDT  →  78246.50 USDT │"
    const priceMatch = stdout.match(/([0-9.]+)\s*USDT/);
    const price = priceMatch ? parseFloat(priceMatch[1]) : null;

    return Response.json({ success: true, symbol, price, raw: stdout });
  } catch (error) {
    console.error('Exec error:', error);
    return Response.json({ success: false, error: error.message }, { status: 500 });
  }
}
