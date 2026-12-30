/***********************************************************************/
/* Open Visualization Data Explorer                                    */
/* (C) Copyright IBM Corp. 1989,1999                                   */
/* ALL RIGHTS RESERVED                                                 */
/* This code licensed under the                                        */
/*    "IBM PUBLIC LICENSE - Open Visualization Data Explorer"          */
/***********************************************************************/

#include <string>

#include <dxconfig.h>
#include "../base/defines.h"





#include "Network.h"
#include "SaveCFGDialog.h"
#include "ControlPanel.h"
#include "Application.h"
#include "ErrorDialogManager.h"
#include "DXStrings.h"


boolean SaveCFGDialog::ClassInitialized = FALSE;

const char *const SaveCFGDialog::DefaultResources[] =
{
        "*dialogTitle:         Save Configuration...",
        "*dirMask:         *.cfg",
        NULL
};

void SaveCFGDialog::saveFile(const char *string)
{
    boolean  result;
    char *op;

    result = this->network->saveCfgFile(string);
    op = "writing";

    if(NOT result)
        ErrorMessage("Error while %s configuration file %s", op, string);

}

SaveCFGDialog::SaveCFGDialog(Widget parent, Network *net) : 
                SaveFileDialog("saveCFGDialog", parent, ".cfg")
{
    this->network= net;
    this->hasCommentButton = FALSE;

    if (NOT SaveCFGDialog::ClassInitialized)
    {
        SaveCFGDialog::ClassInitialized = TRUE;
	this->installDefaultResources(theApplication->getRootWidget());
    }
}

//
// Install the default resources for this class.
//
void SaveCFGDialog::installDefaultResources(Widget  baseWidget)
{
    this->setDefaultResources(baseWidget, SaveCFGDialog::DefaultResources);
    this->SaveFileDialog::installDefaultResources( baseWidget);
}
// FIXME: There is a chunk of code here which belongs in Network.  It actually
// sits in Network::FilenameToCfgname but it's ifdef-ed out.  Remove this one
// and enable that one.
char *SaveCFGDialog::getDefaultFileName()
{
    const char *netname = this->network->getFileName();
    if (!netname)
        return NULL;

    std::string file(netname);
    const std::string extension(".net");
    if (file.size() >= extension.size() &&
        file.compare(file.size() - extension.size(), extension.size(), extension) == 0)
        file.erase(file.size() - extension.size());

    return Network::FilenameToCfgname(file.c_str());
}
