import 'package:flutter/material.dart';
import '../services/service_auth.dart';
import 'ecran_liste_titres.dart';
import 'ecran_inscription.dart';

class EcranConnexion extends StatefulWidget {
  final ServiceAuth? auth;

  const EcranConnexion({super.key, this.auth});

  @override
  State<EcranConnexion> createState() => _EcranConnexionState();
}

class _EcranConnexionState extends State<EcranConnexion> {
  final _cleFormulaire = GlobalKey<FormState>();
  final _controleurEmail = TextEditingController();
  final _controleurMotDePasse = TextEditingController();
  late final ServiceAuth _auth = widget.auth ?? ServiceAuth();

  bool _chargement = false;
  String? _erreur;

  Future<void> _seConnecter() async {
    if (!_cleFormulaire.currentState!.validate()) return;

    setState(() {
      _chargement = true;
      _erreur = null;
    });

    try {
      await _auth.connexion(
        email: _controleurEmail.text.trim(),
        motDePasse: _controleurMotDePasse.text,
      );
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => const EcranListeTitres()),
      );
    } catch (e) {
      setState(() => _erreur = "Email ou mot de passe incorrect.");
    } finally {
      if (mounted) setState(() => _chargement = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Connexion")),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Form(
          key: _cleFormulaire,
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Icon(Icons.show_chart, size: 64, color: Colors.indigo),
              const SizedBox(height: 8),
              Text("BRVM Advisor", style: Theme.of(context).textTheme.headlineSmall, textAlign: TextAlign.center),
              const SizedBox(height: 32),
              TextFormField(
                controller: _controleurEmail,
                keyboardType: TextInputType.emailAddress,
                decoration: const InputDecoration(labelText: "Email", border: OutlineInputBorder()),
                validator: (valeur) => (valeur == null || !valeur.contains("@")) ? "Email invalide" : null,
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: _controleurMotDePasse,
                obscureText: true,
                decoration: const InputDecoration(labelText: "Mot de passe", border: OutlineInputBorder()),
                validator: (valeur) =>
                    (valeur == null || valeur.length < 8) ? "8 caractères minimum" : null,
              ),
              const SizedBox(height: 8),
              if (_erreur != null)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  child: Text(_erreur!, style: const TextStyle(color: Colors.red)),
                ),
              const SizedBox(height: 8),
              ElevatedButton(
                onPressed: _chargement ? null : _seConnecter,
                child: _chargement
                    ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2))
                    : const Text("Se connecter"),
              ),
              const SizedBox(height: 12),
              TextButton(
                onPressed: () {
                  Navigator.of(context).push(
                    MaterialPageRoute(builder: (_) => const EcranInscription()),
                  );
                },
                child: const Text("Pas encore de compte ? S'inscrire"),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
