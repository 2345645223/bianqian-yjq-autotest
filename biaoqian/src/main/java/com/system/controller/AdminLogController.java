package com.system.controller;

import com.system.entity.OperationLog;
import com.system.service.OperationLogService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

import java.util.List;

@Controller
@RequestMapping("/admin/log")
public class AdminLogController {
    
    @Autowired
    private OperationLogService logService;
    
    @GetMapping("/list")
    public String list(Model model) {
        List<OperationLog> logs = logService.findAll();
        model.addAttribute("logs", logs);
        return "admin/log/list";
    }
}

