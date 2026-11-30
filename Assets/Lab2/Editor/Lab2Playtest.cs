using UnityEditor;
using UnityEditor.SceneManagement;

namespace Lab2.EditorTools
{
    /// <summary>
    /// Автоматический прогон прототипа: готовит ассеты, открывает сцену и входит в Play Mode.
    /// Скриншоты и бенчмарк делает сам прототип (см. Lab2Bootstrap.CaptureRoutine),
    /// потому что при входе в Play Mode происходит перезагрузка домена и подписки
    /// редактора сбрасываются.
    /// </summary>
    public static class Lab2Playtest
    {
        const string ScenePath = "Assets/Lab2/Lab2.unity";

        public static void Run()
        {
            Lab2Setup.EnsureAssets();
            EditorSceneManager.OpenScene(ScenePath);
            EditorApplication.EnterPlaymode();
        }
    }
}
