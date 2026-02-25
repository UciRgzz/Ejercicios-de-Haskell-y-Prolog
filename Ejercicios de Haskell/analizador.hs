module Main where

import Data.List (nub)
import Data.Maybe (mapMaybe)

-- Estructura para cada entrada del log
data LogEntry = LogEntry
    { ipAddr :: String
    , path   :: String
    , status :: Int
    } deriving (Show)

-- Parsea una línea del log: "IP /ruta CODIGO"
parseLog :: String -> Maybe LogEntry
parseLog line =
    case words line of
        [ip, p, code] ->
            case reads code of
                [(n, "")] -> Just (LogEntry ip p n)
                _         -> Nothing
        _ -> Nothing

-- Analiza la lista de logs y retorna (total, errores, ips_unicas)
analyzeLogs :: [LogEntry] -> (Int, Int, [String])
analyzeLogs logs = (total, errors, ips)
  where
    total  = length logs
    errors = length (filter (\e -> status e == 404 || status e == 500) logs)
    ips    = nub (map ipAddr logs)

-- Formatea la salida como JSON para que Python pueda leerlo
formatJSON :: (Int, Int, [String]) -> String
formatJSON (total, errs, ips) =
    "{\n" ++
    "  \"total\": "    ++ show total ++ ",\n" ++
    "  \"errores\": "  ++ show errs  ++ ",\n" ++
    "  \"ips_unicas\": " ++ showList ips ++ "\n" ++
    "}"
  where
    showList xs = "[" ++ concatMap (\x -> "\"" ++ x ++ "\",") (init xs)
                      ++ "\"" ++ last xs ++ "\"]"

main :: IO ()
main = do
    contents <- readFile "server.log"
    let ls      = lines contents
        entries = mapMaybe parseLog ls
        result  = analyzeLogs entries
        (total, errs, ips) = result

    -- Salida legible en consola
    putStrLn "=== Analizador de Logs del Servidor ==="
    putStrLn $ "Total de peticiones : " ++ show total
    putStrLn $ "Errores (404/500)   : " ++ show errs
    putStrLn $ "IPs unicas          : " ++ show (length ips)
    mapM_ (\ip -> putStrLn $ "  - " ++ ip) ips

    -- Salida JSON para Python
    writeFile "resultado.json" (formatJSON result)
    putStrLn "\n[JSON guardado en resultado.json]"
