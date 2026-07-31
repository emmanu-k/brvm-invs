import 'dart:convert';
import 'package:http/http.dart' as http;
import 'stockage_jeton.dart';

/// Gère l'inscription, la connexion, et le stockage sécurisé du jeton JWT.
///
/// Le client HTTP et le stockage sont injectables (paramètres optionnels)
/// pour permettre de tester cette classe sans réseau ni plugin natif —
/// voir test/services/service_auth_test.dart.
class ServiceAuth {
  final String urlBase;
  final http.Client _client;
  final StockageJeton _stockage;
  static const String _cleJeton = "jwt_access_token";

  ServiceAuth({
    this.urlBase = "https://api.votre-domaine.com",
    http.Client? client,
    StockageJeton? stockage,
  })  : _client = client ?? http.Client(),
        _stockage = stockage ?? StockageJetonSecurise();

  Future<void> inscription({required String email, required String motDePasse}) async {
    final reponse = await _client.post(
      Uri.parse("$urlBase/auth/inscription"),
      headers: {"Content-Type": "application/json"},
      body: jsonEncode({"email": email, "mot_de_passe": motDePasse}),
    );

    if (reponse.statusCode != 201) {
      final corps = jsonDecode(utf8.decode(reponse.bodyBytes));
      throw Exception(corps["detail"] ?? "Erreur lors de l'inscription");
    }
  }

  Future<void> connexion({required String email, required String motDePasse}) async {
    // L'endpoint /auth/connexion attend un formulaire OAuth2 (x-www-form-urlencoded),
    // pas du JSON — c'est la convention FastAPI/OAuth2PasswordRequestForm.
    final reponse = await _client.post(
      Uri.parse("$urlBase/auth/connexion"),
      headers: {"Content-Type": "application/x-www-form-urlencoded"},
      body: {"username": email, "password": motDePasse},
    );

    if (reponse.statusCode != 200) {
      throw Exception("Email ou mot de passe incorrect");
    }

    final corps = jsonDecode(utf8.decode(reponse.bodyBytes));
    await _stockage.ecrire(_cleJeton, corps["access_token"]);
  }

  Future<void> deconnexion() async {
    await _stockage.supprimer(_cleJeton);
  }

  Future<String?> recupererJeton() async {
    return _stockage.lire(_cleJeton);
  }

  Future<bool> estConnecte() async {
    final jeton = await recupererJeton();
    return jeton != null && jeton.isNotEmpty;
  }
}
