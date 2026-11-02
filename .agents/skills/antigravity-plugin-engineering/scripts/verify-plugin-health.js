#!/usr/bin/env node
/**
 * verify-plugin-health.js
 * 
 * Script de diagnóstico y certificación clínica para Plugins de Google Antigravity.
 * Se conecta al Language Server local a través de Connect/gRPC sobre HTTP
 * para auditar el estado real de los plugins registrados, el recuento de skills y las MCP tools.
 * 
 * Uso: node verify-plugin-health.js
 */

const http = require('node:http');

const addr = process.env.ANTIGRAVITY_LS_ADDRESS || '127.0.0.1:54525';
const [host, port] = addr.split(':');
const token = process.env.ANTIGRAVITY_CSRF_TOKEN || '';

function rpc(method, body = {}) {
  return new Promise((resolve, reject) => {
    const postData = JSON.stringify(body);
    const req = http.request({
      hostname: host,
      port: Number(port),
      path: '/exa.language_server_pb.LanguageServerService/' + method,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-codeium-csrf-token': token,
        'Content-Length': Buffer.byteLength(postData)
      }
    }, res => {
      let data = '';
      res.on('data', c => data += c);
      res.on('end', () => {
        try {
          resolve(JSON.parse(data));
        } catch (e) {
          resolve(data);
        }
      });
    });
    req.on('error', reject);
    req.write(postData);
    req.end();
  });
}

async function main() {
  console.log('===============================================================');
  console.log(' 🔍 AUDITORÍA FORENSE DE PLUGINS & MCP SERVERS EN ANTIGRAVITY  ');
  console.log(` Conectando a Language Server en http://${addr}`);
  console.log('===============================================================\n');

  try {
    const pluginsRes = await rpc('GetAllPlugins');
    const plugins = pluginsRes.plugins || [];
    console.log(`📦 PLUGINS REGISTRADOS ENCONTRADOS: ${plugins.length}\n`);

    for (const p of plugins) {
      const skillsCount = p.skills ? p.skills.length : 0;
      const mcpCount = p.mcpServers ? p.mcpServers.length : 0;
      const rulesCount = p.rules ? p.rules.length : 0;
      const hasSkills = skillsCount > 0;

      console.log(`• Plugin: "${p.name || 'sin_nombre'}" (${p.displayName || 'Sin Display Name'})`);
      console.log(`  - Ruta: ${p.path || 'N/A'}`);
      console.log(`  - Versión: ${p.version || '1.0.0'}`);
      console.log(`  - Pestaña Skills en UI: ${hasSkills ? '✅ VISIBLE' : '❌ OCULTA (0 skills detectadas)'}`);
      console.log(`  - Skills (${skillsCount}): ${p.skills ? p.skills.map(s => s.name).join(', ') : 'Ninguna'}`);
      console.log(`  - Reglas (${rulesCount}): ${p.rules ? p.rules.map(r => r.name || r.id).join(', ') : 'Ninguna'}`);
      console.log(`  - Servidores MCP asociados (${mcpCount}):`);
      if (p.mcpServers) {
        for (const s of p.mcpServers) {
          const isKeyCollision = s.originalServerName === p.name;
          console.log(`    * Key original: "${s.originalServerName}" | Composite ID: "${s.serverName}"`);
          if (isKeyCollision) {
            console.log(`      ⚠️ ALERTA: La clave coincide con el nombre del plugin. Riesgo de bloqueo de tools.`);
          } else {
            console.log(`      ✅ Clave desacoplada correctamente.`);
          }
        }
      }
      console.log('');
    }

    console.log('---------------------------------------------------------------');
    console.log('⚙️ ESTADO DE EJECUCIÓN DE SERVIDORES MCP (GetMcpServerStates)');
    console.log('---------------------------------------------------------------\n');

    const mcpRes = await rpc('GetMcpServerStates');
    const states = mcpRes.states || [];

    for (const s of states) {
      const spec = s.spec || {};
      const toolsCount = s.tools ? s.tools.length : 0;
      const disabledCount = spec.disabledTools ? spec.disabledTools.length : 0;
      const enabledCount = toolsCount - disabledCount;
      const statusIcon = s.status === 'MCP_SERVER_STATUS_READY' ? '🟢' : '🔴';

      console.log(`${statusIcon} Servidor: "${spec.serverName || 'desconocido'}"`);
      console.log(`   Estado: ${s.status}`);
      console.log(`   Tools totales: ${toolsCount} | Habilitadas: ${enabledCount} | Deshabilitadas: ${disabledCount}`);

      if (disabledCount > 0) {
        console.log(`   ⚠️ TOOLS BLOQUEADAS (${disabledCount}): ${spec.disabledTools.join(', ')}`);
        const overflowTools = spec.disabledTools.filter(t => `mcp_${spec.serverName}_${t}`.length > 64);
        if (overflowTools.length > 0) {
          console.log(`   🚨 VIOLACIÓN LEY 6 DETECTADA: ${overflowTools.length} tool(s) superan 64 caracteres en su identificador eager (regex ^[a-zA-Z0-9_-]{1,64}$):`);
          for (const t of overflowTools) {
            const full = `mcp_${spec.serverName}_${t}`;
            console.log(`      * "${t}" -> "${full}" (${full.length} chars > 64)`);
          }
          console.log(`      👉 REMEDIACIÓN: Acortar el pluginId o la clave del servidor para que len(pluginId) + len(serverKey) <= 24.`);
        }
      } else {
        console.log(`   ✅ 100% de herramientas activas.`);
      }
      console.log('');
    }

    console.log('===============================================================');
    console.log(' 🏁 AUDITORÍA COMPLETADA');
    console.log('===============================================================');
  } catch (err) {
    console.error('❌ Error conectando al Language Server:', err.message);
    console.error('Asegúrate de que Antigravity esté en ejecución y las variables ANTIGRAVITY_LS_ADDRESS y ANTIGRAVITY_CSRF_TOKEN estén disponibles.');
  }
}

main().catch(console.error);
